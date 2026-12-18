from datetime import datetime
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
import math

def snapshot(source, parameters):
    return {"source": {k: source.get(k, "Unknown") for k in ("report","mapping","sheet","header","first","last","loaded")}, "parameters": dict(parameters)}

def selection(values):
    return "\n".join(map(str, values)) if values else "All"

def append_info(path, kind, metadata, results, optional_label, optional_value):
    wb = load_workbook(path)
    try:
        # Reserve the exact metadata tab name even if a course has that name.
        for ws in wb.worksheets:
            if ws.title.casefold() == "export_info":
                old = ws.title
                n = 2
                while f"Export_Info ({n})".casefold() in {s.casefold() for s in wb.sheetnames}: n += 1
                ws.title = f"Export_Info ({n})"
                for row in wb["Summary"]:
                    for cell in row:
                        if cell.hyperlink and cell.hyperlink.target == f"#'{old}'!A1":
                            cell.hyperlink = f"#'{ws.title}'!A1"
        ws = wb.create_sheet("Export_Info")
        now = datetime.now().astimezone()
        def section(title):
            ws.append([title])
            r = ws.max_row
            ws.merge_cells(start_row=r,start_column=1,end_row=r,end_column=2)
            cell=ws.cell(r,1)
            cell.fill=PatternFill("solid",fgColor="294B79")
            cell.font=Font(bold=True,color="FFFFFF")
            ws.row_dimensions[r].height=23
        def entry(label,value):
            # Force text to remain literal, including strings beginning with '='.
            ws.append([label,value])
            a,b=ws[ws.max_row]
            a.font=Font(bold=True,color="233C60")
            if isinstance(value,str): b.data_type="s"
            b.alignment=Alignment(wrap_text=True,vertical="top")
            if isinstance(value,str):
                ws.row_dimensions[ws.max_row].height=min(409,15*sum(max(1,math.ceil(len(line)/75)) for line in value.split("\n")))
        section("EXPORT INFORMATION")
        for k,v in [("Application","Mazinga 3000 Next"),("Version","3.0.0-beta.1"),("Report type",kind),("Export date",now.date().isoformat()),("Export time",now.strftime("%H:%M:%S %z")),(optional_label,optional_value or "Not specified")]: entry(k,v)
        section("SOURCE FILES")
        source=metadata["source"]
        for label,key in [("Training Gap Report","report"),("Reference Mapping","mapping"),("Source worksheet","sheet"),("Header row","header"),("First course column","first"),("Last course column","last"),("Dataset loaded at","loaded")]:
            value=source[key]
            if key in ("report","mapping"): value=Path(str(value)).name
            entry(label,value)
        section("EXPORT PARAMETERS")
        for k,v in metadata["parameters"].items(): entry(k,v)
        section("RESULTS")
        for k,v in results.items(): entry(k,int(v))
        ws.column_dimensions["A"].width=32
        ws.column_dimensions["B"].width=80
        ws.freeze_panes="B2"
        wb.save(path)
    finally:
        wb.close()
