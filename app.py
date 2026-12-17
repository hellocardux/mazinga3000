import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
import pandas as pd
import threading
import re
from datetime import datetime
from engine import MazingaEngine
from excel_exporter import (
    build_class_export_filename,
    build_role_export_filename,
    sanitize_filename_component,
    write_class_planner_workbook,
)
from version_info import (
    APP_NAME,
    APP_TITLE,
    APP_VERSION,
    PRODUCT_CREDITS,
    VERSION_HISTORY,
)


def course_title_matches(course_title, search_text):
    """Case-insensitive title-only substring match for the course quick search."""
    def normalize(value):
        words_only = re.sub(r"[^\w]+", " ", str(value or ""), flags=re.UNICODE)
        return " ".join(words_only.split()).casefold()

    normalized_title = normalize(course_title)
    normalized_search = normalize(search_text)
    return normalized_search in normalized_title

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")

class MazingaApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title(APP_TITLE)
        self.geometry("1200x820")
        self.minsize(1050, 720)
        self.configure(fg_color="#FFFFFF")

        self.engine = MazingaEngine()
        self.report_path = ""
        self.available_sheets = []

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ------------------- MINIMAL B&W PALETTE -------------------
        self.colors = {
            "bg": "#FFFFFF",
            "sidebar": "#F9F9F9",
            "card": "#FFFFFF",
            "border": "#E5E5E5",
            "text": "#000000",
            "text_muted": "#666666",
            "accent": "#000000",
            "accent_hover": "#333333",
            "neutral": "#F5F5F5",
            "neutral_hover": "#EEEEEE",
            "success": "#000000",
            "error": "#E00000"
        }
        
        # Best modern font on Windows
        self.font_family = "Segoe UI"

        # ------------------- SIDEBAR -------------------
        self.sidebar_frame = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color=self.colors["sidebar"], border_width=0, border_color=self.colors["border"])
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        
        # Border emulation
        border_line = ctk.CTkFrame(self, width=1, corner_radius=0, fg_color=self.colors["border"])
        border_line.grid(row=0, column=0, sticky="nse")
        
        self.sidebar_frame.grid_rowconfigure(6, weight=1)
        
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text=f"{APP_NAME.upper()} {APP_VERSION}", font=ctk.CTkFont(family=self.font_family, size=20, weight="bold"), text_color=self.colors["text"])
        self.logo_label.grid(row=0, column=0, padx=20, pady=(30, 0), sticky="w")
        self.sub_logo = ctk.CTkLabel(self.sidebar_frame, text="Data Intelligence", font=ctk.CTkFont(family=self.font_family, size=11), text_color=self.colors["text_muted"])
        self.sub_logo.grid(row=1, column=0, padx=20, pady=(0, 40), sticky="w")
        
        button_font = ctk.CTkFont(family=self.font_family, size=13, weight="bold")
        
        # Navigation Buttons
        self.btn_nav_setup = ctk.CTkButton(self.sidebar_frame, text="1. Settings & Data", font=button_font, fg_color="transparent", text_color=self.colors["text_muted"], hover_color=self.colors["neutral_hover"], anchor="w", command=self.show_setup_frame)
        self.btn_nav_setup.grid(row=2, column=0, padx=10, pady=5, sticky="ew")
        
        self.btn_nav_sim = ctk.CTkButton(self.sidebar_frame, text="2. Class Planner", font=button_font, fg_color="transparent", text_color=self.colors["text_muted"], hover_color=self.colors["neutral_hover"], anchor="w", command=self.show_sim_frame, state="disabled")
        self.btn_nav_sim.grid(row=3, column=0, padx=10, pady=5, sticky="ew")
        
        self.btn_nav_roles = ctk.CTkButton(self.sidebar_frame, text="3. Role Analytics", font=button_font, fg_color="transparent", text_color=self.colors["text_muted"], hover_color=self.colors["neutral_hover"], anchor="w", command=self.show_roles_frame, state="disabled")
        self.btn_nav_roles.grid(row=4, column=0, padx=10, pady=5, sticky="nwe")

        self.btn_nav_info = ctk.CTkButton(self.sidebar_frame, text="4. Info & Version", font=button_font, fg_color="transparent", text_color=self.colors["text_muted"], hover_color=self.colors["neutral_hover"], anchor="w", command=self.show_info_frame)
        self.btn_nav_info.grid(row=5, column=0, padx=10, pady=5, sticky="ew")
        
        # Guide Button
        self.btn_help = ctk.CTkButton(self.sidebar_frame, text="\u24D8 Useful Guide", font=button_font, fg_color="transparent", text_color=self.colors["text_muted"], hover_color=self.colors["neutral_hover"], anchor="w", command=self.show_help)
        self.btn_help.grid(row=6, column=0, padx=10, pady=5, sticky="ew")

        # Credits at bottom
        self.credits_label = ctk.CTkLabel(self.sidebar_frame, text=PRODUCT_CREDITS,
                                        font=ctk.CTkFont(family=self.font_family, size=9), 
                                        text_color=self.colors["text_muted"], justify="left")
        self.credits_label.grid(row=7, column=0, padx=20, pady=20, sticky="sw")
        
        # Removed appearance mode switcher to enforce the B&W elegant interface
        
        # ------------------- MAIN FRAMES -------------------
        self.setup_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.sim_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.roles_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.info_frame = ctk.CTkFrame(self, fg_color="transparent")
        
        self._build_setup_frame()
        self._build_sim_frame()
        self._build_roles_frame()
        self._build_info_frame()

        self.show_setup_frame()
        self.check_auto_discovery()

    def sanitize_filename(self, name):
        return sanitize_filename_component(name)

    def _hide_all_frames(self):
        self.setup_frame.grid_forget()
        self.sim_frame.grid_forget()
        self.roles_frame.grid_forget()
        self.info_frame.grid_forget()
        
        # Reset sidebar highlights
        for btn in [self.btn_nav_setup, self.btn_nav_sim, self.btn_nav_roles, self.btn_nav_info]:
            btn.configure(fg_color="transparent", text_color=self.colors["text_muted"])

    def show_setup_frame(self):
        self._hide_all_frames()
        self.setup_frame.grid(row=0, column=1, padx=40, pady=40, sticky="nsew")
        self.btn_nav_setup.configure(fg_color=self.colors["neutral"], text_color=self.colors["text"])
        
    def show_sim_frame(self):
        self._hide_all_frames()
        self.sim_frame.grid(row=0, column=1, padx=40, pady=40, sticky="nsew")
        self.btn_nav_sim.configure(fg_color=self.colors["neutral"], text_color=self.colors["text"])

    def show_roles_frame(self):
        self._hide_all_frames()
        self.roles_frame.grid(row=0, column=1, padx=40, pady=40, sticky="nsew")
        self.btn_nav_roles.configure(fg_color=self.colors["neutral"], text_color=self.colors["text"])

    def show_info_frame(self):
        self._hide_all_frames()
        self.info_frame.grid(row=0, column=1, padx=40, pady=40, sticky="nsew")
        self.btn_nav_info.configure(fg_color=self.colors["neutral"], text_color=self.colors["text"])

    def show_help(self):
        help_win = ctk.CTkToplevel(self)
        help_win.title(f"{APP_NAME} {APP_VERSION} - Help & Credits")
        help_win.geometry("600x550")
        help_win.configure(fg_color=self.colors["bg"])
        help_win.attributes("-topmost", True)
        
        # Center in parent
        x = self.winfo_x() + (self.winfo_width() // 2) - 300
        y = self.winfo_y() + (self.winfo_height() // 2) - 275
        help_win.geometry(f"+{x}+{y}")

        title = ctk.CTkLabel(help_win, text=f"{APP_NAME.upper()} {APP_VERSION} QUICK GUIDE", font=ctk.CTkFont(family=self.font_family, size=20, weight="bold"), text_color=self.colors["text"])
        title.pack(pady=(30, 20))

        guide_text = (
            "1. SETTINGS & DATA:\n"
            "   - Select the Mapping Engine (ReportOpsEngine.xlsx).\n"
            "   - Select the Training Gap report.\n"
            "   - Select the target Excel sheet and press 'DEPLOY MAZINGA 3000'.\n\n"
            "2. CLASS PLANNER:\n"
            "   - Select one or more Courses, Geography (Area/Region) and Language.\n"
            "   - Set the Max Users per class and calculate.\n"
            "   - Export the Class List: the file will include mapped emails, AutoFilters,\n"
            "     and sorted data (Area > Region > Country > Dealer Code).\n\n"
            "3. ROLE ANALYTICS:\n"
            "   - Filter per Role/Area/Region to see distribution + full user list from the report (includes users with no current gaps).\n\n"
            "EXTRA FEATURES:\n"
            "   - Automatic Email Mapping (Numeric IDs handled).\n"
            "   - Auto-detection of files in the current folder.\n"
            "   - Open Report button to launch the generated Excel immediately."
        )

        content = ctk.CTkLabel(help_win, text=guide_text, justify="left", font=ctk.CTkFont(family=self.font_family, size=13), text_color=self.colors["text"])
        content.pack(padx=40, pady=10)

        # Credits
        credits_text = "Credits: " + PRODUCT_CREDITS.replace("\n", " // ")
        credits_lbl = ctk.CTkLabel(help_win, text=credits_text, font=ctk.CTkFont(family=self.font_family, size=11, weight="bold"), text_color=self.colors["text_muted"])
        credits_lbl.pack(pady=(40, 20))

        btn_close = ctk.CTkButton(help_win, text="Got it!", command=help_win.destroy, fg_color=self.colors["accent"], hover_color=self.colors["accent_hover"], corner_radius=0)
        btn_close.pack(pady=10)

    def _build_info_frame(self):
        self.info_frame.grid_columnconfigure(0, weight=1)
        self.info_frame.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(
            self.info_frame,
            text="Info & Version",
            font=ctk.CTkFont(family=self.font_family, size=24, weight="bold"),
            text_color=self.colors["text"],
        ).grid(row=0, column=0, pady=(0, 20), sticky="w")

        version_card = ctk.CTkFrame(
            self.info_frame,
            corner_radius=0,
            fg_color=self.colors["card"],
            border_width=1,
            border_color=self.colors["border"],
        )
        version_card.grid(row=1, column=0, pady=(0, 15), sticky="ew")
        ctk.CTkLabel(
            version_card,
            text=f"{APP_NAME} {APP_VERSION}",
            font=ctk.CTkFont(family=self.font_family, size=20, weight="bold"),
            text_color=self.colors["text"],
        ).pack(anchor="w", padx=20, pady=(18, 4))
        ctk.CTkLabel(
            version_card,
            text="Current installed version  •  Essential Edition",
            font=ctk.CTkFont(family=self.font_family, size=12),
            text_color=self.colors["text_muted"],
        ).pack(anchor="w", padx=20, pady=(0, 18))

        history_frame = ctk.CTkScrollableFrame(
            self.info_frame,
            label_text="Release History",
            label_font=ctk.CTkFont(family=self.font_family, weight="bold", size=13),
            corner_radius=0,
            fg_color=self.colors["card"],
            border_color=self.colors["border"],
            border_width=1,
            label_fg_color=self.colors["neutral"],
            label_text_color=self.colors["text"],
        )
        history_frame.grid(row=2, column=0, sticky="nsew")
        history_frame.grid_columnconfigure(0, weight=1)

        for index, release in enumerate(VERSION_HISTORY):
            card = ctk.CTkFrame(
                history_frame,
                corner_radius=0,
                fg_color=self.colors["bg"],
                border_width=1,
                border_color=self.colors["border"],
            )
            card.grid(row=index, column=0, padx=10, pady=10, sticky="ew")
            ctk.CTkLabel(
                card,
                text=f"Version {release['version']}  —  {release['label']}",
                font=ctk.CTkFont(family=self.font_family, size=15, weight="bold"),
                text_color=self.colors["text"],
            ).pack(anchor="w", padx=18, pady=(14, 6))
            change_text = "\n".join(f"• {item}" for item in release["changes"])
            ctk.CTkLabel(
                card,
                text=change_text,
                justify="left",
                anchor="w",
                wraplength=760,
                font=ctk.CTkFont(family=self.font_family, size=12),
                text_color=self.colors["text_muted"],
            ).pack(anchor="w", fill="x", padx=18, pady=(0, 14))

    def check_auto_discovery(self):
        auto_eng, auto_rep = self.engine.auto_discover_files()
        
        if auto_eng:
            self.engine.mapping_path = auto_eng
            self.lbl_engine.configure(text=f"[\u2713 Auto] {os.path.basename(auto_eng)}", text_color=self.colors["text"])
            
        if auto_rep:
            self.report_path = auto_rep
            self.lbl_report.configure(text=f"[\u2713 Auto] {os.path.basename(auto_rep)}", text_color=self.colors["text"])
            self._load_sheets_for_report(auto_rep)

    def _load_sheets_for_report(self, path):
        sheets = self.engine.get_excel_sheets(path)
        if sheets:
            self.available_sheets = sheets
            self.cmb_sheet.configure(values=sheets)
            # Auto-select "Progress by Member" if it exists
            if "Progress by Member" in sheets:
                self.cmb_sheet.set("Progress by Member")
            else:
                self.cmb_sheet.set(sheets[0])
            self.cmb_sheet.configure(state="normal")

    # ==========================================
    # 1. SETUP & LOAD FRAME
    # ==========================================
    def _build_setup_frame(self):
        self.setup_frame.grid_columnconfigure(0, weight=1)
        
        title = ctk.CTkLabel(self.setup_frame, text="Data Source Configuration", font=ctk.CTkFont(family=self.font_family, size=24, weight="bold"), text_color=self.colors["text"])
        title.grid(row=0, column=0, pady=(0, 20), sticky="w")
        
        desc = ctk.CTkLabel(self.setup_frame, text="Select the mapping engine and the training gap report to begin.", font=ctk.CTkFont(family=self.font_family, size=13), text_color=self.colors["text_muted"])
        desc.grid(row=1, column=0, pady=(0, 20), sticky="w")
        
        # --- FILES ---
        files_card = ctk.CTkFrame(self.setup_frame, corner_radius=0, fg_color=self.colors["card"], border_width=1, border_color=self.colors["border"])
        files_card.grid(row=2, column=0, pady=10, sticky="ew")
        files_card.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(files_card, text="1. Mapping Engine File:", font=ctk.CTkFont(family=self.font_family, weight="bold"), text_color=self.colors["text"]).grid(row=0, column=0, padx=20, pady=20, sticky="w")
        self.lbl_engine = ctk.CTkLabel(files_card, text="Not selected", text_color=self.colors["error"])
        self.lbl_engine.grid(row=0, column=1, padx=10, pady=20, sticky="w")
        ctk.CTkButton(files_card, text="Browse", width=100, font=ctk.CTkFont(family=self.font_family), fg_color=self.colors["neutral"], text_color=self.colors["text"], hover_color=self.colors["neutral_hover"], border_width=1, border_color=self.colors["border"], corner_radius=0, command=self.browse_engine).grid(row=0, column=2, padx=20, pady=20)
        
        ctk.CTkLabel(files_card, text="2. Training Gap Report:", font=ctk.CTkFont(family=self.font_family, weight="bold"), text_color=self.colors["text"]).grid(row=1, column=0, padx=20, pady=(0, 20), sticky="w")
        self.lbl_report = ctk.CTkLabel(files_card, text="Not selected", text_color=self.colors["error"])
        self.lbl_report.grid(row=1, column=1, padx=10, pady=(0, 20), sticky="w")
        ctk.CTkButton(files_card, text="Browse", width=100, font=ctk.CTkFont(family=self.font_family), fg_color=self.colors["neutral"], text_color=self.colors["text"], hover_color=self.colors["neutral_hover"], border_width=1, border_color=self.colors["border"], corner_radius=0, command=self.browse_report).grid(row=1, column=2, padx=20, pady=(0, 20))
        
        # --- EXCEL PARAMETERS ---
        params_card = ctk.CTkFrame(self.setup_frame, corner_radius=0, fg_color=self.colors["card"], border_width=1, border_color=self.colors["border"])
        params_card.grid(row=3, column=0, pady=20, sticky="ew")
        
        ctk.CTkLabel(params_card, text="Data Structure Mapping", font=ctk.CTkFont(family=self.font_family, size=15, weight="bold"), text_color=self.colors["text"]).grid(row=0, column=0, columnspan=4, padx=20, pady=(20, 10), sticky="w")
        
        ctk.CTkLabel(params_card, text="Target Sheet:", font=ctk.CTkFont(family=self.font_family), text_color=self.colors["text"]).grid(row=1, column=0, padx=20, pady=10, sticky="w")
        self.cmb_sheet = ctk.CTkOptionMenu(params_card, font=ctk.CTkFont(family=self.font_family), values=["(Select a file first)"], state="disabled", width=200, fg_color=self.colors["bg"], text_color=self.colors["text"], button_color=self.colors["bg"], button_hover_color=self.colors["neutral_hover"], corner_radius=0)
        self.cmb_sheet.grid(row=1, column=1, padx=10, pady=10, sticky="w")
        
        ctk.CTkLabel(params_card, text="Header Row Number:", font=ctk.CTkFont(family=self.font_family), text_color=self.colors["text"]).grid(row=2, column=0, padx=20, pady=(10, 20), sticky="w")
        self.ent_header = ctk.CTkEntry(params_card, font=ctk.CTkFont(family=self.font_family), width=100, border_color=self.colors["border"], fg_color=self.colors["bg"], text_color=self.colors["text"], corner_radius=0)
        self.ent_header.insert(0, "4")
        self.ent_header.grid(row=2, column=1, padx=10, pady=(10, 20), sticky="w")
        
        ctk.CTkLabel(params_card, text="Courses Start Col:", font=ctk.CTkFont(family=self.font_family), text_color=self.colors["text"]).grid(row=1, column=2, padx=(40, 10), pady=10, sticky="w")
        self.ent_course_start = ctk.CTkEntry(params_card, font=ctk.CTkFont(family=self.font_family), width=80, border_color=self.colors["border"], fg_color=self.colors["bg"], text_color=self.colors["text"], corner_radius=0)
        self.ent_course_start.insert(0, "K")
        self.ent_course_start.grid(row=1, column=3, padx=10, pady=10, sticky="w")
        
        ctk.CTkLabel(params_card, text="Courses End Col:", font=ctk.CTkFont(family=self.font_family), text_color=self.colors["text"]).grid(row=2, column=2, padx=(40, 10), pady=(10, 20), sticky="w")
        self.ent_course_end = ctk.CTkEntry(params_card, font=ctk.CTkFont(family=self.font_family), width=80, border_color=self.colors["border"], fg_color=self.colors["bg"], text_color=self.colors["text"], corner_radius=0)
        self.ent_course_end.insert(0, "AUTO")
        self.ent_course_end.grid(row=2, column=3, padx=10, pady=(10, 20), sticky="w")

        # --- PROCESS ACTION ---
        btn_frame = ctk.CTkFrame(self.setup_frame, fg_color="transparent")
        btn_frame.grid(row=4, column=0, sticky="ew", pady=(20, 10))
        
        self.btn_process = ctk.CTkButton(btn_frame, text="DEPLOY MAZINGA 3000", font=ctk.CTkFont(family=self.font_family, size=13, weight="bold"), fg_color=self.colors["accent"], hover_color=self.colors["accent_hover"], corner_radius=0, height=45, command=self.process_data)
        self.btn_process.pack(side="left")
        
        self.lbl_status = ctk.CTkLabel(btn_frame, text="Ready to load.", font=ctk.CTkFont(family=self.font_family, slant="italic"), text_color=self.colors["text_muted"])
        self.lbl_status.pack(side="left", padx=20)

    def browse_engine(self):
        path = filedialog.askopenfilename(title="Select Engine File", filetypes=[("Excel files", "*.xlsx")])
        if path:
            self.lbl_engine.configure(text=f"[\u2713 Manual] {os.path.basename(path)}", text_color=self.colors["text"])
            self.engine.mapping_path = path

    def browse_report(self):
        path = filedialog.askopenfilename(title="Select Training Gap Report", filetypes=[("Excel files", "*.xlsx;*.xls;*.xlsb")])
        if path:
            self.report_path = path
            self.lbl_report.configure(text=f"[\u2713 Manual] {os.path.basename(path)}", text_color=self.colors["text"])
            self._load_sheets_for_report(path)

    def process_data(self):
        if not self.report_path:
            messagebox.showwarning("Warning", "Please select a report file first.")
            return
        if not self.engine.mapping_path:
            messagebox.showwarning("Warning", "Please select the mapping engine file first.")
            return

        hdr = self.ent_header.get()
        c_s = self.ent_course_start.get()
        c_e = self.ent_course_end.get()
        sheet = self.cmb_sheet.get()

        self.btn_process.configure(state="disabled", text="PROCESSING...")
        self.lbl_status.configure(text="Status: Loading Engine Data...", text_color=self.colors["text_muted"])
        self.update_idletasks()
        
        def load_thread():
            try:
                self.engine.load_mapping_engine()
                self.lbl_status.configure(text="Status: Parsing Excel Report (this may take a minute)...")
                
                self.engine.load_report_data(self.report_path, sheet_name=sheet, header_row=hdr, course_start_col=c_s, course_end_col=c_e)
                
                # Report both full population (for Role Analytics fidelity to original monthly report)
                # and gapped users (actionable for Class Planner). df_users is the new full master.
                eng = self.engine
                n_users = eng.df_users['User ID'].nunique() if getattr(eng, 'df_users', None) is not None and len(eng.df_users) > 0 else 0
                n_gapped = eng.df['User ID'].nunique() if eng.df is not None and len(eng.df) > 0 else 0
                self.lbl_status.configure(text=f"\u2713 Loaded: {n_users:,} users from report ({n_gapped:,} with training gaps).", text_color=self.colors["success"])
                
                self.update_simulator_ui()
                self.update_roles_ui()
                
                self.btn_nav_sim.configure(state="normal")
                self.btn_nav_roles.configure(state="normal")
                self.btn_process.configure(state="normal", text="DEPLOY MAZINGA 3000")
                self.after(0, self.show_sim_frame)
                
            except Exception as e:
                self.lbl_status.configure(text="Status: Error during loading — check target sheet", text_color=self.colors["error"])
                self.btn_process.configure(state="normal", text="DEPLOY MAZINGA 3000")
                messagebox.showerror("Data Error", str(e))
                
        threading.Thread(target=load_thread, daemon=True).start()

    # ==========================================
    # 2. CLASS SIMULATOR FRAME
    # ==========================================
    def _build_sim_frame(self):
        self.sim_frame.grid_columnconfigure((0, 1), weight=1)
        self.sim_frame.grid_rowconfigure(3, weight=1)
        
        title = ctk.CTkLabel(self.sim_frame, text="Class Planning Simulator", font=ctk.CTkFont(family=self.font_family, size=24, weight="bold"), text_color=self.colors["text"])
        title.grid(row=0, column=0, columnspan=2, pady=(0, 20), sticky="w")
        
        controls_card = ctk.CTkFrame(self.sim_frame, corner_radius=0, fg_color=self.colors["card"], border_width=1, border_color=self.colors["border"])
        controls_card.grid(row=1, column=0, columnspan=2, pady=10, sticky="ew")
        ctk.CTkLabel(controls_card, text="Max Users / Class:", font=ctk.CTkFont(family=self.font_family, weight="bold"), text_color=self.colors["text"]).pack(side="left", padx=(20, 10), pady=16)
        self.ent_max_sim = ctk.CTkEntry(controls_card, font=ctk.CTkFont(family=self.font_family), width=80, border_color=self.colors["border"], fg_color=self.colors["bg"], text_color=self.colors["text"], corner_radius=0)
        self.ent_max_sim.insert(0, "12")
        self.ent_max_sim.pack(side="left", pady=16)

        ctk.CTkLabel(controls_card, text="Select at least one target course below.", font=ctk.CTkFont(family=self.font_family), text_color=self.colors["text_muted"]).pack(side="left", padx=25, pady=16)

        courses_card = ctk.CTkFrame(self.sim_frame, height=185, fg_color=self.colors["card"], border_color=self.colors["border"], border_width=1, corner_radius=0)
        courses_card.grid(row=2, column=0, columnspan=2, pady=10, sticky="ew")
        courses_card.grid_columnconfigure(0, weight=1)
        courses_card.grid_rowconfigure(1, weight=1)

        courses_header = ctk.CTkFrame(courses_card, height=42, fg_color=self.colors["neutral"], corner_radius=0)
        courses_header.grid(row=0, column=0, sticky="ew")
        courses_header.grid_columnconfigure(0, weight=1)

        self.lbl_courses_header = ctk.CTkLabel(courses_header, text="Target Courses (Required) — 0 selected · 0 shown", font=ctk.CTkFont(family=self.font_family, weight="bold", size=13), text_color=self.colors["text"])
        self.lbl_courses_header.grid(row=0, column=0, padx=14, pady=8, sticky="w")

        self.course_search_var = ctk.StringVar(value="")
        self.ent_course_search = ctk.CTkEntry(courses_header, width=300, height=30, textvariable=self.course_search_var, placeholder_text="Search course title...", font=ctk.CTkFont(family=self.font_family, size=12), border_color=self.colors["border"], fg_color=self.colors["bg"], text_color=self.colors["text"], corner_radius=0)
        self.ent_course_search.grid(row=0, column=1, padx=(10, 6), pady=6, sticky="e")

        self.btn_clear_course_search = ctk.CTkButton(courses_header, text="Clear", width=58, height=30, font=ctk.CTkFont(family=self.font_family, size=11), corner_radius=0, fg_color=self.colors["card"], border_color=self.colors["border"], border_width=1, text_color=self.colors["text"], hover_color=self.colors["neutral_hover"], command=lambda: self.course_search_var.set(""))
        self.btn_clear_course_search.grid(row=0, column=2, padx=(0, 8), pady=6)

        self.scroll_courses = ctk.CTkScrollableFrame(courses_card, height=125, fg_color=self.colors["card"], corner_radius=0)
        self.scroll_courses.grid(row=1, column=0, sticky="ew")
        self.scroll_courses.grid_columnconfigure(0, weight=1)
        self.all_courses = []
        self.course_vars = {}
        self.course_search_var.trace_add("write", self._on_course_search_changed)

        self.scroll_geo = ctk.CTkScrollableFrame(self.sim_frame, label_text="Geographies (Regions/Areas)", label_font=ctk.CTkFont(family=self.font_family, weight="bold", size=13), fg_color=self.colors["card"], border_color=self.colors["border"], border_width=1, corner_radius=0, label_fg_color=self.colors["neutral"], label_text_color=self.colors["text"])
        self.scroll_geo.grid(row=3, column=0, padx=(0, 10), pady=10, sticky="nsew")
        self.geo_vars = {}

        self.scroll_lang = ctk.CTkScrollableFrame(self.sim_frame, label_text="Languages", label_font=ctk.CTkFont(family=self.font_family, weight="bold", size=13), fg_color=self.colors["card"], border_color=self.colors["border"], border_width=1, corner_radius=0, label_fg_color=self.colors["neutral"], label_text_color=self.colors["text"])
        self.scroll_lang.grid(row=3, column=1, padx=(10, 0), pady=10, sticky="nsew")
        self.lang_vars = {}

        result_frame = ctk.CTkFrame(self.sim_frame, fg_color="transparent")
        result_frame.grid(row=4, column=0, columnspan=2, pady=(8, 0), sticky="ew")
        result_frame.grid_columnconfigure(1, weight=1)
        self.lbl_sim_result = ctk.CTkLabel(result_frame, text="Recommended: -- Classes (-- Assignments)", font=ctk.CTkFont(family=self.font_family, size=16, weight="bold"), text_color=self.colors["text"])
        self.lbl_sim_result.grid(row=0, column=0, padx=(0, 20), sticky="nw")
        self.txt_sim_details = ctk.CTkTextbox(result_frame, height=72, corner_radius=0, border_width=1, border_color=self.colors["border"], fg_color=self.colors["card"], text_color=self.colors["text"], font=ctk.CTkFont(family=self.font_family, size=12))
        self.txt_sim_details.grid(row=0, column=1, sticky="ew")
        self.txt_sim_details.insert("1.0", "Per-course results will appear here.")
        self.txt_sim_details.configure(state="disabled")

        bottom_frame = ctk.CTkFrame(self.sim_frame, fg_color="transparent")
        bottom_frame.grid(row=5, column=0, columnspan=2, pady=(10, 0), sticky="ew")
        
        btn_calc = ctk.CTkButton(bottom_frame, text="CALCULATE", width=150, height=45, corner_radius=0, font=ctk.CTkFont(family=self.font_family, weight="bold", size=13), fg_color=self.colors["accent"], hover_color=self.colors["accent_hover"], text_color="#FFFFFF", command=self.do_simulate)
        btn_calc.pack(side="left", pady=10)

        # New Open Report Button
        self.btn_open_report = ctk.CTkButton(bottom_frame, text="Open Report", height=40, font=ctk.CTkFont(family=self.font_family), corner_radius=0, fg_color=self.colors["card"], border_color=self.colors["border"], border_width=1, text_color=self.colors["text"], hover_color=self.colors["neutral_hover"], command=self.open_last_report)
        # Initially hidden until export is made
        
        btn_export = ctk.CTkButton(bottom_frame, text="Export User List", height=40, font=ctk.CTkFont(family=self.font_family), corner_radius=0, fg_color=self.colors["card"], border_color=self.colors["border"], border_width=1, text_color=self.colors["text"], hover_color=self.colors["neutral_hover"], command=self.export_sim_detail)
        btn_export.pack(side="right", pady=10)
        
        self.last_exported_file = ""

    def open_last_report(self):
        if self.last_exported_file and os.path.exists(self.last_exported_file):
            try:
                os.startfile(self.last_exported_file)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to open report:\n{e}")

    def update_simulator_ui(self):
        if not self.engine.courses_list: return
        for widget in self.scroll_geo.winfo_children(): widget.destroy()
        for widget in self.scroll_lang.winfo_children(): widget.destroy()

        self.all_courses = [str(course) for course in self.engine.courses_list]
        self.course_vars = {
            course: ctk.StringVar(value="") for course in self.all_courses
        }
        self.course_search_var.set("")
        self._render_course_checkboxes()

        self.geo_vars = {}
        for g in self.engine.geography_list:
            var = ctk.StringVar(value="")
            cb = ctk.CTkCheckBox(self.scroll_geo, font=ctk.CTkFont(family=self.font_family), text=g, variable=var, onvalue=g, offvalue="", border_color=self.colors["border"], hover_color=self.colors["accent"], fg_color=self.colors["accent"], text_color=self.colors["text"], corner_radius=0, border_width=2)
            cb.pack(anchor="w", pady=5, padx=10)
            self.geo_vars[g] = var
            
        self.lang_vars = {}
        for l in self.engine.languages_list:
            var = ctk.StringVar(value="")
            cb = ctk.CTkCheckBox(self.scroll_lang, font=ctk.CTkFont(family=self.font_family), text=l, variable=var, onvalue=l, offvalue="", border_color=self.colors["border"], hover_color=self.colors["accent"], fg_color=self.colors["accent"], text_color=self.colors["text"], corner_radius=0, border_width=2)
            cb.pack(anchor="w", pady=5, padx=10)
            self.lang_vars[l] = var

    def _on_course_search_changed(self, *_args):
        self._render_course_checkboxes()

    def _render_course_checkboxes(self):
        if not hasattr(self, "scroll_courses"):
            return

        for widget in self.scroll_courses.winfo_children():
            widget.destroy()

        query = self.course_search_var.get() if hasattr(self, "course_search_var") else ""
        visible_courses = [
            course for course in self.all_courses
            if course_title_matches(course, query)
        ]

        for course in visible_courses:
            cb = ctk.CTkCheckBox(
                self.scroll_courses,
                font=ctk.CTkFont(family=self.font_family),
                text=course,
                variable=self.course_vars[course],
                onvalue=course,
                offvalue="",
                border_color=self.colors["border"],
                hover_color=self.colors["accent"],
                fg_color=self.colors["accent"],
                text_color=self.colors["text"],
                corner_radius=0,
                border_width=2,
                command=self._update_course_selection_header,
            )
            cb.pack(anchor="w", fill="x", pady=4, padx=10)

        if not visible_courses:
            ctk.CTkLabel(
                self.scroll_courses,
                text="No course titles match this search.",
                font=ctk.CTkFont(family=self.font_family, size=12),
                text_color=self.colors["text_muted"],
            ).pack(anchor="w", padx=12, pady=12)

        self._update_course_selection_header(len(visible_courses))

    def _update_course_selection_header(self, visible_count=None):
        selected_count = len(self._selected_courses())
        if visible_count is None:
            query = self.course_search_var.get()
            visible_count = sum(
                course_title_matches(course, query) for course in self.all_courses
            )
        self.lbl_courses_header.configure(
            text=f"Target Courses (Required) — {selected_count} selected · {visible_count} shown"
        )

    def _selected_courses(self):
        return [course for course, var in self.course_vars.items() if var.get()]

    def _max_users_per_class(self):
        try:
            value = int(self.ent_max_sim.get())
            return value if value > 0 else 12
        except (TypeError, ValueError):
            return 12

    def do_simulate(self):
        courses = self._selected_courses()
        if not courses:
            messagebox.showwarning("Selection Required", "Please select at least one target course.")
            return
        g = [v.get() for v in self.geo_vars.values() if v.get()]
        l = [v.get() for v in self.lang_vars.values() if v.get()]
        plans = self.engine.build_course_plans(courses, g, l, self._max_users_per_class())
        total_assignments = sum(plan['total_users'] for plan in plans)
        total_classes = sum(plan['num_classes'] for plan in plans)
        self.lbl_sim_result.configure(text=f"Recommended: {total_classes} Classes ({total_assignments} Assignments)")
        details = "\n".join(
            f"{plan['course']}: {plan['num_classes']} classes / {plan['total_users']} users"
            for plan in plans
        )
        self.txt_sim_details.configure(state="normal")
        self.txt_sim_details.delete("1.0", "end")
        self.txt_sim_details.insert("1.0", details)
        self.txt_sim_details.configure(state="disabled")

    def _ask_optional_report_author(self):
        result = {"value": ""}
        dialog = ctk.CTkToplevel(self)
        dialog.title("Optional Report Author")
        dialog.geometry("480x220")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="Who is generating this report?", font=ctk.CTkFont(family=self.font_family, size=16, weight="bold")).pack(anchor="w", padx=25, pady=(25, 8))
        ctk.CTkLabel(dialog, text="Optional: the name will be added at the beginning of the filename.", font=ctk.CTkFont(family=self.font_family, size=11), text_color=self.colors["text_muted"]).pack(anchor="w", padx=25)
        entry = ctk.CTkEntry(dialog, width=430, corner_radius=0)
        entry.pack(padx=25, pady=18)

        buttons = ctk.CTkFrame(dialog, fg_color="transparent")
        buttons.pack(fill="x", padx=25)

        def finish(value=""):
            result["value"] = value.strip()
            dialog.grab_release()
            dialog.destroy()

        ctk.CTkButton(buttons, text="Skip", width=100, corner_radius=0, fg_color=self.colors["card"], border_width=1, border_color=self.colors["border"], text_color=self.colors["text"], hover_color=self.colors["neutral_hover"], command=lambda: finish("")).pack(side="left")
        ctk.CTkButton(buttons, text="Continue", width=120, corner_radius=0, fg_color=self.colors["accent"], hover_color=self.colors["accent_hover"], command=lambda: finish(entry.get())).pack(side="right")
        entry.bind("<Return>", lambda _event: finish(entry.get()))
        dialog.protocol("WM_DELETE_WINDOW", lambda: finish(""))
        entry.focus_set()
        self.wait_window(dialog)
        return result["value"]

    def export_sim_detail(self):
        courses = self._selected_courses()
        if not courses:
            messagebox.showwarning("Selection Required", "Please select at least one target course.")
            return
        g = [v.get() for v in self.geo_vars.values() if v.get()]
        l = [v.get() for v in self.lang_vars.values() if v.get()]
        plans = self.engine.build_course_plans(courses, g, l, self._max_users_per_class())
        author = self._ask_optional_report_author()
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        initial_name = build_class_export_filename(courses, author, timestamp)
        path = filedialog.asksaveasfilename(defaultextension=".xlsx", initialfile=initial_name, filetypes=[("Excel", "*.xlsx")])
        if path:
            try:
                write_class_planner_workbook(path, plans)
                self.last_exported_file = path
                self.btn_open_report.pack(side="right", padx=10, pady=10)
                total_rows = sum(plan['total_users'] for plan in plans)
                messagebox.showinfo("Done", f"Exported {len(plans)} course(s) and {total_rows} user assignments.")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    # ==========================================
    # 3. ROLE DISTRIBUTION FRAME
    # ==========================================
    def _build_roles_frame(self):
        self.roles_frame.grid_columnconfigure((0, 1, 2), weight=1)
        self.roles_frame.grid_rowconfigure(2, weight=1)
        
        title = ctk.CTkLabel(self.roles_frame, text="Role Analytics & Distribution", font=ctk.CTkFont(family=self.font_family, size=24, weight="bold"), text_color=self.colors["text"])
        title.grid(row=0, column=0, columnspan=3, pady=(0, 20), sticky="w")
        
        controls_card = ctk.CTkFrame(self.roles_frame, corner_radius=0, fg_color=self.colors["card"], border_width=1, border_color=self.colors["border"])
        controls_card.grid(row=1, column=0, columnspan=3, pady=10, sticky="ew")
        
        ctk.CTkLabel(controls_card, text="Max Users per Class (Default 80):", font=ctk.CTkFont(family=self.font_family, weight="bold"), text_color=self.colors["text"]).pack(side="left", padx=20, pady=20)
        self.ent_max_role = ctk.CTkEntry(controls_card, font=ctk.CTkFont(family=self.font_family), width=80, border_color=self.colors["border"], fg_color=self.colors["bg"], text_color=self.colors["text"], corner_radius=0)
        self.ent_max_role.insert(0, "80")
        self.ent_max_role.pack(side="left", pady=20)

        ctk.CTkLabel(controls_card, text="Course Name (Optional):", font=ctk.CTkFont(family=self.font_family, weight="bold"), text_color=self.colors["text"]).pack(side="left", padx=(35, 10), pady=20)
        self.ent_role_course = ctk.CTkEntry(controls_card, font=ctk.CTkFont(family=self.font_family), width=260, placeholder_text="Added to output filename", border_color=self.colors["border"], fg_color=self.colors["bg"], text_color=self.colors["text"], corner_radius=0)
        self.ent_role_course.pack(side="left", padx=(0, 20), pady=20)

        self.scroll_roles = ctk.CTkScrollableFrame(self.roles_frame, label_text="Roles (Required)", label_font=ctk.CTkFont(family=self.font_family, weight="bold", size=13), corner_radius=0, fg_color=self.colors["card"], border_color=self.colors["border"], border_width=1, label_fg_color=self.colors["neutral"], label_text_color=self.colors["text"])
        self.scroll_roles.grid(row=2, column=0, padx=(0, 10), pady=10, sticky="nsew")
        self.role_vars = {}
        
        self.scroll_areas = ctk.CTkScrollableFrame(self.roles_frame, label_text="Areas (Optional)", label_font=ctk.CTkFont(family=self.font_family, weight="bold", size=13), corner_radius=0, fg_color=self.colors["card"], border_color=self.colors["border"], border_width=1, label_fg_color=self.colors["neutral"], label_text_color=self.colors["text"])
        self.scroll_areas.grid(row=2, column=1, padx=10, pady=10, sticky="nsew")
        self.area_vars = {}
        
        self.scroll_regs = ctk.CTkScrollableFrame(self.roles_frame, label_text="Regions (Optional)", label_font=ctk.CTkFont(family=self.font_family, weight="bold", size=13), corner_radius=0, fg_color=self.colors["card"], border_color=self.colors["border"], border_width=1, label_fg_color=self.colors["neutral"], label_text_color=self.colors["text"])
        self.scroll_regs.grid(row=2, column=2, padx=(10, 0), pady=10, sticky="nsew")
        self.reg_vars = {}
        
        bottom_frame = ctk.CTkFrame(self.roles_frame, fg_color="transparent")
        bottom_frame.grid(row=3, column=0, columnspan=3, pady=20, sticky="ew")
        
        btn_calc = ctk.CTkButton(bottom_frame, text="GENERATE REPORT", height=45, width=200, corner_radius=0, font=ctk.CTkFont(family=self.font_family, weight="bold", size=13), fg_color=self.colors["accent"], hover_color=self.colors["accent_hover"], text_color="#FFFFFF", command=self.do_role_dist)
        btn_calc.pack(side="left", pady=10)
        
        # Open Report button (hidden until export)
        self.btn_open_role_report = ctk.CTkButton(bottom_frame, text="Open Report", height=40, font=ctk.CTkFont(family=self.font_family), corner_radius=0, fg_color=self.colors["card"], border_color=self.colors["border"], border_width=1, text_color=self.colors["text"], hover_color=self.colors["neutral_hover"], command=self.open_last_role_report)
        
        self.last_role_exported_file = ""

    def open_last_role_report(self):
        if self.last_role_exported_file and os.path.exists(self.last_role_exported_file):
            try:
                os.startfile(self.last_role_exported_file)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to open report:\n{e}")

    def update_roles_ui(self):
        for widget in self.scroll_roles.winfo_children(): widget.destroy()
        for widget in self.scroll_areas.winfo_children(): widget.destroy()
        for widget in self.scroll_regs.winfo_children(): widget.destroy()
        
        self.role_vars = {}
        for r in self.engine.roles_list:
            var = ctk.StringVar(value="")
            cb = ctk.CTkCheckBox(self.scroll_roles, font=ctk.CTkFont(family=self.font_family), text=r, variable=var, onvalue=r, offvalue="", border_color=self.colors["border"], hover_color=self.colors["accent"], fg_color=self.colors["accent"], text_color=self.colors["text"], corner_radius=0, border_width=2)
            cb.pack(anchor="w", pady=5, padx=10)
            self.role_vars[r] = var
            
        self.area_vars = {}
        for a in self.engine.areas_list:
            var = ctk.StringVar(value="")
            cb = ctk.CTkCheckBox(self.scroll_areas, font=ctk.CTkFont(family=self.font_family), text=a, variable=var, onvalue=a, offvalue="", border_color=self.colors["border"], hover_color=self.colors["accent"], fg_color=self.colors["accent"], text_color=self.colors["text"], corner_radius=0, border_width=2)
            cb.pack(anchor="w", pady=5, padx=10)
            self.area_vars[a] = var
            
        self.reg_vars = {}
        for reg in self.engine.regions_list:
            var = ctk.StringVar(value="")
            cb = ctk.CTkCheckBox(self.scroll_regs, font=ctk.CTkFont(family=self.font_family), text=reg, variable=var, onvalue=reg, offvalue="", border_color=self.colors["border"], hover_color=self.colors["accent"], fg_color=self.colors["accent"], text_color=self.colors["text"], corner_radius=0, border_width=2)
            cb.pack(anchor="w", pady=5, padx=10)
            self.reg_vars[reg] = var

    def do_role_dist(self):
        sel_r = [v.get() for v in self.role_vars.values() if v.get()]
        if not sel_r:
            messagebox.showwarning("Warning", "Please select at least one role.")
            return
            
        sel_a = [v.get() for v in self.area_vars.values() if v.get()]
        sel_reg = [v.get() for v in self.reg_vars.values() if v.get()]
        try: max_u = int(self.ent_max_role.get())
        except: max_u = 80
            
        summary, lang_stats, area_stats, full_list = self.engine.calculate_role_distribution(sel_r, sel_a, sel_reg, max_u)
        
        if full_list is None:
            messagebox.showinfo("Info", "No users found.")
            return
            
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        initial_name = build_role_export_filename(self.ent_role_course.get(), timestamp)
        path = filedialog.asksaveasfilename(defaultextension=".xlsx", initialfile=initial_name, filetypes=[("Excel", "*.xlsx")])
        if path:
            try:
                from openpyxl.utils import get_column_letter
                with pd.ExcelWriter(path, engine='openpyxl') as writer:
                    summary.to_excel(writer, sheet_name='Summary', index=False)
                    lang_stats.to_excel(writer, sheet_name='By_Language', index=False)
                    area_stats.to_excel(writer, sheet_name='By_Area', index=False)
                    full_list.to_excel(writer, sheet_name='User_List', index=False)
                    
                    # Apply auto-fit and auto-filter to every sheet
                    for sheet_name in writer.sheets:
                        ws = writer.sheets[sheet_name]
                        for i, col in enumerate(ws.columns, 1):
                            max_length = 0
                            col_letter = get_column_letter(i)
                            for cell in col:
                                try:
                                    if cell.value and len(str(cell.value)) > max_length:
                                        max_length = len(str(cell.value))
                                except:
                                    pass
                            ws.column_dimensions[col_letter].width = max_length + 3
                        # AutoFilter on entire data range
                        max_row = ws.max_row
                        max_col = ws.max_column
                        ws.auto_filter.ref = f"A1:{get_column_letter(max_col)}{max_row}"
                        
                self.last_role_exported_file = path
                self.btn_open_role_report.pack(side="left", padx=10, pady=10)
                messagebox.showinfo("Success", f"File saved:\n{path}")
            except Exception as e:
                messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    app = MazingaApp()
    app.mainloop()
