import pandas as pd
import numpy as np
import os
import json
import sys

from excel_exporter import DETAIL_COLUMNS, SUMMARY_COLUMNS

class MazingaEngine:
    def __init__(self):
        self.config_file = "mazinga_config.json"
        self.mapping_path = self._load_mapping_path()
        self.df = None
        self.df_users = None   # deduplicated master (one row per UID, for canonical attrs + email lookup)
        self.df_report = None  # full normalized rows from the report (may have multiple rows per UID); used to determine which UIDs match role/geo criteria (filter-then-dedup-UID)
        self.dict_langs = {}
        self.dict_emails = {}
        self.courses_list = []
        self.geography_list = []
        self.languages_list = []
        self.roles_list = []
        self.areas_list = []
        self.regions_list = []

    def auto_discover_files(self):
        """Scans current directory to find potential engine and report files."""
        if getattr(sys, 'frozen', False):
            base_dir = os.path.dirname(sys.executable)
        else:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            
        detected_engine = ""
        detected_report = ""
        
        try:
            for f in os.listdir(base_dir):
                if not f.endswith(('.xlsx', '.xls', '.xlsb')): continue
                f_lower = f.lower()
                
                # ReportOpsEngine
                if "reportopsengine" in f_lower and not f.startswith('~$'):
                    detected_engine = os.path.join(base_dir, f)
                
                # Training Report pattern
                if all(x in f_lower for x in ["certification", "attendance", "score"]) and not f.startswith('~$'):
                    detected_report = os.path.join(base_dir, f)
        except:
            pass
            
        return detected_engine, detected_report

    def get_excel_sheets(self, file_path):
        """Returns the list of sheet names from an Excel file without loading data."""
        try:
            xls = pd.ExcelFile(file_path)
            return xls.sheet_names
        except:
            return []

    def _load_mapping_path(self):
        if getattr(sys, 'frozen', False):
            self.config_file = os.path.join(os.path.dirname(sys.executable), "mazinga_config.json")
        else:
            self.config_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mazinga_config.json")

        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r") as f:
                    config = json.load(f)
                    return config.get("mapping_path", "")
            except:
                pass
        return ""

    def save_mapping_path(self, path):
        self.mapping_path = path
        with open(self.config_file, "w") as f:
            json.dump({"mapping_path": path}, f)

    def load_mapping_engine(self, path=None):
        if path:
            self.save_mapping_path(path)
        
        if not self.mapping_path or not os.path.exists(self.mapping_path):
            raise FileNotFoundError("Mapping file ReportOpsEngine.xlsx not found.")

        # Load Nation -> Language (Sheet 0)
        df_lang = pd.read_excel(self.mapping_path, sheet_name=0, header=0)
        if len(df_lang.columns) >= 2:
            # Assuming Col A = Nation, Col B = Language
            self.dict_langs = pd.Series(df_lang.iloc[:, 1].values, index=df_lang.iloc[:, 0].str.strip()).to_dict()

        # Load Email mapping (Sheet "email")
        try:
            # We use header=None because the actual data starts way below line 1
            df_email = pd.read_excel(self.mapping_path, sheet_name="email", header=None)
            
            # UserID is consistently in Col E (index 4), Email is in Col H (index 7)
            if len(df_email.columns) >= 8:
                    for _, row in df_email.iterrows():
                        # Extract ID from Col E (index 4)
                        raw_id = row.iloc[4]
                        uid = ""
                        if pd.notna(raw_id) and str(raw_id).strip() != "":
                            try:
                                uid = str(int(float(str(raw_id).strip())))
                            except ValueError:
                                uid = str(raw_id).strip().lower()
                        
                        if uid and uid != 'nan':
                            # Ensure we read fname (Col F, idx 5), lname (Col G, idx 6), email (Col H, idx 7)
                            fname = str(row.iloc[5]).strip() if pd.notna(row.iloc[5]) else ""
                            lname = str(row.iloc[6]).strip() if pd.notna(row.iloc[6]) else ""
                            email = str(row.iloc[7]).strip() if pd.notna(row.iloc[7]) else ""
                            self.dict_emails[uid] = {"fname": fname, "lname": lname, "email": email}
        except Exception as e:
            print(f"Warning loading email mapping: {e}")

    def _find_col_by_keywords(self, df, keywords):
        for col in df.columns:
            col_lower = str(col).lower().strip()
            for kw in keywords:
                if kw in col_lower:
                    return col
        return None

    def load_report_data(self, file_path, sheet_name=0, header_row=4, course_start_col="K", course_end_col="AUTO"):
        """
        header_row is 1-indexed (as users see in Excel), so row 4 in Excel is index 3 in Pandas.
        """
        header_idx = int(header_row) - 1
        df_raw = pd.read_excel(file_path, sheet_name=sheet_name, header=header_idx)

        required_cols = ["Area", "Region", "Nation", "User ID", "Fullname", "Role Description", "Dealer Code", "Dealer Name"]
        col_mapping = {}
        for rc in required_cols:
            found = False
            for c in df_raw.columns:
                if str(c).strip().lower() == rc.lower():
                    col_mapping[rc] = c
                    found = True
                    break
            if not found:
                error_msg = f"Required column '{rc}' not found.\n(Sheet: {sheet_name}, Header: {header_row})\n\nFound columns are: {', '.join([str(x) for x in df_raw.columns[:15]])}..."
                raise ValueError(error_msg)

        def col_letter_to_index(letter):
            letter = letter.upper()
            idx = 0
            for char in letter:
                idx = idx * 26 + (ord(char) - ord('A') + 1)
            return idx - 1

        start_idx = col_letter_to_index(course_start_col)
        
        end_idx = start_idx
        if str(course_end_col).strip().upper() == "AUTO":
            for i, col_name in enumerate(df_raw.columns):
                if 'completed training courses' in str(col_name).lower():
                    end_idx = i - 1
                    break
            if end_idx <= start_idx:
                end_idx = len(df_raw.columns) - 1 # Fallback to last column
        else:
            end_idx = col_letter_to_index(course_end_col)
        
        course_cols = df_raw.columns[start_idx:end_idx+1].tolist()
        self.courses_list = course_cols

        id_vars = [col_mapping[rc] for rc in required_cols]

        def parse_uid(x):
            if pd.isna(x) or str(x).strip() == "": return ""
            try: return str(int(float(str(x).strip())))
            except ValueError: return str(x).strip().lower()

        def map_lang(nation):
            n = str(nation).strip()
            return self.dict_langs.get(n, f"N/A ({n})")

        uid_col = col_mapping['User ID']

        # --- Build normalized report rows (may contain multiple rows per UID) ---
        # The source "Progress by Member" sheet often has 1.4x rows vs unique UIDs (e.g. 4559 rows / 3168 UIDs).
        # Critically, ~1000 UIDs appear with *multiple different Role Description* (and sometimes different Area/Region)
        # across their rows (primary + secondary roles, re-assignments, etc.).
        #
        # Expected behavior for Role Analytics (per user): given the selected roles (+ optional areas/regions),
        # consider a person as matching if *any* of their rows in the monthly report satisfy the criteria,
        # then deduplicate by User ID to count unique people.
        #
        # Previous approach (global drop_duplicates on UID right after load, keeping the *first* row's Role/Area)
        # caused under-counting: a UID that has the target role in a "later" record would have a different
        # Role kept in df_users, fail the .isin(selected_roles) later, and be silently dropped from the
        # User_List and counts — even though the source report clearly lists them under that role.
        #
        # Solution: keep a full normalized `df_report` (all qualifying rows), derive UI lists from it (complete options),
        # build df_users as the deduplicated master (for canonical lookup if needed), and in calculate_role_distribution
        # do the criteria filter on the report rows *first*, then drop_duplicates(['User ID']).

        df_report = df_raw[id_vars].copy()
        df_report['User ID'] = df_report[uid_col].apply(parse_uid)
        df_report = df_report[df_report['User ID'] != 'nan']
        df_report = df_report[df_report['User ID'] != '']

        for rc in ['Area', 'Region', 'Nation', 'Fullname', 'Role Description', 'Dealer Code', 'Dealer Name']:
            c = col_mapping[rc]
            df_report[rc] = df_report[c].fillna('').astype(str).str.strip()
        df_report['Language'] = df_report[col_mapping['Nation']].apply(map_lang)

        report_keep = ['User ID', 'Area', 'Region', 'Nation', 'Fullname', 'Role Description', 'Dealer Code', 'Dealer Name', 'Language']
        self.df_report = df_report[report_keep].copy()

        # Deduplicated master (one per UID). We keep it for potential future canonical use / email consistency,
        # but Role Analytics filtering + counts now use df_report (filter rows by criteria → dedup UID).
        self.df_users = self.df_report.drop_duplicates(subset=['User ID']).copy()

        # 2) Gaps / training needs (unchanged logic, for Class Planner + summaries)
        df_melt = pd.melt(df_raw, id_vars=id_vars, value_vars=course_cols, var_name='Course', value_name='Status')

        df_melt['Status_Clean'] = df_melt['Status'].astype(str).str.replace('\xa0', ' ').str.strip().str.lower()
        
        target_statuses = ["future quarter", "not attended", "pending"]
        df_filtered = df_melt[df_melt['Status_Clean'].isin(target_statuses)].copy()

        df_filtered['Language'] = df_filtered[col_mapping['Nation']].apply(map_lang)

        self.df = pd.DataFrame()
        self.df['User ID'] = df_filtered[col_mapping['User ID']].apply(parse_uid)
        
        self.df['Course'] = df_filtered['Course']
        self.df['Area'] = df_filtered[col_mapping['Area']].fillna('').astype(str).str.strip()
        self.df['Region'] = df_filtered[col_mapping['Region']].fillna('').astype(str).str.strip()
        self.df['Nation'] = df_filtered[col_mapping['Nation']].fillna('').astype(str).str.strip()
        self.df['Language'] = df_filtered['Language']
        self.df['Fullname'] = df_filtered[col_mapping['Fullname']].fillna('').astype(str).str.strip()
        self.df['Role Description'] = df_filtered[col_mapping['Role Description']].fillna('').astype(str).str.strip()
        self.df['Dealer Code'] = df_filtered[col_mapping['Dealer Code']].fillna('').astype(str).str.strip()
        self.df['Dealer Name'] = df_filtered[col_mapping['Dealer Name']].fillna('').astype(str).str.strip()
        
        # Remove empty UserIDs and completely duplicate rows
        self.df = self.df[self.df['User ID'] != 'nan']
        self.df = self.df[self.df['User ID'] != '']
        self.df = self.df.drop_duplicates()

        # Build helpers lists from the FULL report rows (so all roles/areas that appear for anyone are offered
        # in the Role Analytics checkboxes, including secondary roles for multi-role people).
        self.areas_list = sorted([a for a in self.df_report['Area'].unique() if a])
        self.regions_list = sorted([r for r in self.df_report['Region'].unique() if r])
        
        self.geography_list = self.regions_list.copy()
        for a in self.areas_list:
            self.geography_list.append(f"(Area) {a}")
        self.geography_list = sorted(self.geography_list)
        
        self.languages_list = sorted(self.df_report['Language'].unique())
        self.roles_list = sorted([r for r in self.df_report['Role Description'].unique() if r])

    def get_training_summary(self):
        """Returns dataframe with Course | Area | Region | Language | Users to Train"""
        if self.df is None: return None
        
        # Count unique users per combination
        grouped = self.df.groupby(['Course', 'Area', 'Region', 'Language'])['User ID'].nunique().reset_index()
        grouped.rename(columns={'User ID': 'Users to Train'}, inplace=True)
        return grouped

    def _filter_class_rows(self, course, selected_geographies=None, selected_languages=None):
        """Return one row per matching user for a course and the active filters."""
        if self.df is None:
            return pd.DataFrame(columns=self.df.columns if self.df is not None else [])

        selected_geographies = selected_geographies or []
        selected_languages = selected_languages or []
        mask = self.df['Course'] == course

        if selected_geographies:
            geo_mask = pd.Series(False, index=self.df.index)
            for geo in selected_geographies:
                if geo.startswith("(Area) "):
                    area_val = geo.replace("(Area) ", "")
                    geo_mask = geo_mask | (self.df['Area'] == area_val)
                else:
                    geo_mask = geo_mask | (self.df['Region'] == geo)
            mask = mask & geo_mask
            
        if selected_languages:
            mask = mask & self.df['Language'].isin(selected_languages)
            
        return self.df[mask].copy().drop_duplicates(subset=['User ID'])

    def calculate_classes(self, course, selected_geographies=None, selected_languages=None, max_users=12):
        filtered = self._filter_class_rows(course, selected_geographies, selected_languages)
        total_users = len(filtered)

        num_classes = int(np.ceil(total_users / max_users)) if max_users > 0 else 0
        return total_users, num_classes

    def _format_class_detail(self, filtered):
        filtered = filtered.copy()
        # Enhance with email mapping
        emails = []
        for _, row in filtered.iterrows():
            uid = str(row['User ID']).strip().lower()
            if uid in self.dict_emails:
                ext = self.dict_emails[uid]
                em = ext.get('email', 'N/A')
                # Optional: replace name if missing
                if not row['Fullname'] and ext.get('fname'):
                    filtered.at[row.name, 'Fullname'] = f"{ext.get('fname')} {ext.get('lname')}".strip()
                emails.append(em)
            else:
                emails.append('N/A')
        
        filtered['Email'] = emails
        
        # Output format
        filtered.rename(columns={'Nation': 'Country', 'Role Description': 'Role'}, inplace=True)
        res = filtered[DETAIL_COLUMNS].copy()
        # Sort values: D, C, B, A in Excel means Area is the primary grouping, then Region, then Country, then Dealer Code
        res.sort_values(by=['Area', 'Region', 'Country', 'Dealer Code'], ascending=[True, True, True, True], inplace=True)
        res.reset_index(drop=True, inplace=True)
        return res

    def get_class_detail_list(self, course, selected_geographies=None, selected_languages=None):
        filtered = self._filter_class_rows(course, selected_geographies, selected_languages)
        return self._format_class_detail(filtered)

    def build_course_plans(self, courses, selected_geographies=None, selected_languages=None, max_users=12):
        """Build calculation, detail and summary data for every selected course."""
        plans = []
        for course in courses:
            filtered = self._filter_class_rows(
                course, selected_geographies, selected_languages
            )
            detail = self._format_class_detail(filtered)
            total_users = len(detail)
            num_classes = int(np.ceil(total_users / max_users)) if max_users > 0 else 0

            if detail.empty:
                summary = pd.DataFrame(columns=SUMMARY_COLUMNS)
            else:
                summary = (
                    detail.groupby(['Area', 'Region', 'Language'], dropna=False)['User ID']
                    .nunique()
                    .reset_index(name='Users to Train')
                    .sort_values(by=['Area', 'Region', 'Language'])
                    .reset_index(drop=True)
                )

            plans.append({
                'course': course,
                'total_users': total_users,
                'num_classes': num_classes,
                'detail': detail,
                'summary': summary,
            })
        return plans

    def calculate_role_distribution(self, selected_roles, selected_areas=None, selected_regions=None, max_users=80):
        if self.df_report is None: return None, None, None, None

        selected_areas = selected_areas or []
        selected_regions = selected_regions or []
        
        # Filter at *row* level on the full report records (see long comment in load_report_data).
        # This implements the expected semantics: a UID "corresponds to the criteria" if it has
        # at least one row in the monthly report whose Role (and Area/Region if specified) matches.
        # Only *after* this row filter do we deduplicate by User ID to count unique people.
        # This prevents the previous under-count where global UID dedup (keeping "first" Role)
        # would drop people who appear under the target role in a non-first record.
        mask = self.df_report['Role Description'].isin(selected_roles)
        
        geo_mask = pd.Series(True, index=self.df_report.index)
        if selected_areas or selected_regions:
            geo_mask = pd.Series(False, index=self.df_report.index)
            if selected_areas:
                geo_mask = geo_mask | self.df_report['Area'].isin(selected_areas)
            if selected_regions:
                geo_mask = geo_mask | self.df_report['Region'].isin(selected_regions)
                
        mask = mask & geo_mask
        
        # The original VBA creates an entirely new unique user list across ALL selected courses
        # but Role Distribution usually looks at the whole filtered base, regardless of course.
        matching_rows = self.df_report[mask].copy()
        filtered = matching_rows.drop_duplicates(subset=['User ID'])
        
        if len(filtered) == 0:
            return None, None, None, None
            
        # 1. Summary Table (Area, Region, Role 1, Role 2...)
        summary = pd.pivot_table(filtered, values='User ID', index=['Area', 'Region'], columns=['Role Description'], aggfunc='nunique', fill_value=0).reset_index()
        # Ensure all selected roles are columns even if 0
        for r in selected_roles:
            if r not in summary.columns:
                summary[r] = 0
                
        # 2. Sessions by Language
        lang_stats = filtered.groupby('Language')['User ID'].nunique().reset_index()
        lang_stats.rename(columns={'User ID': 'Users'}, inplace=True)
        lang_stats['Sessions'] = np.ceil(lang_stats['Users'] / max_users).astype(int)
        
        # 3. Sessions by Area
        area_stats = filtered.groupby('Area')['User ID'].nunique().reset_index()
        area_stats.rename(columns={'User ID': 'Users'}, inplace=True)
        area_stats['Sessions'] = np.ceil(area_stats['Users'] / max_users).astype(int)
        
        # 4. Filtered Full Users List
        emails = []
        for _, row in filtered.iterrows():
            uid = str(row['User ID']).strip().lower()
            if uid in self.dict_emails:
                ext = self.dict_emails[uid]
                em = ext.get('email', 'N/A')
                if not row['Fullname'] and ext.get('fname'):
                    filtered.at[row.name, 'Fullname'] = f"{ext.get('fname')} {ext.get('lname')}".strip()
                emails.append(em)
            else:
                emails.append('N/A')
        
        filtered['Email'] = emails
        filtered.rename(columns={'Nation': 'Country', 'Role Description': 'Role'}, inplace=True)
        cols_final = ["Area", "Region", "Country", "Dealer Code", "Dealer Name", "User ID", "Fullname", "Role", "Language", "Email"]
        
        return summary, lang_stats, area_stats, filtered[cols_final]
