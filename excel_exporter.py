"""Excel and filename helpers used by Mazinga 3000 exports."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable, Mapping, Sequence

import pandas as pd
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


DETAIL_COLUMNS = [
    "Area",
    "Region",
    "Country",
    "Dealer Code",
    "Dealer Name",
    "User ID",
    "Fullname",
    "Role",
    "Language",
    "Email",
]
SUMMARY_COLUMNS = ["Area", "Region", "Language", "Users to Train"]


def sanitize_filename_component(value: object) -> str:
    """Return a compact Windows-safe filename component."""
    text = re.sub(r"[\\/*?:\"<>|]", "", str(value or ""))
    return " ".join(text.split()).strip(" .")


def build_class_export_filename(
    courses: Sequence[str], author: str = "", timestamp: str = ""
) -> str:
    if len(courses) == 1:
        course_part = sanitize_filename_component(courses[0]) or "Course"
        base = f"Detail_{course_part}"
    else:
        base = "Detail_Multiple_Courses"

    author_part = sanitize_filename_component(author)
    if author_part:
        base = f"{author_part}_{base}"
    if timestamp:
        base = f"{base}_{timestamp}"
    return f"{base}.xlsx"


def build_role_export_filename(course_name: str = "", timestamp: str = "") -> str:
    base = "Role_Distribution"
    course_part = sanitize_filename_component(course_name)
    if course_part:
        base = f"{base}_{course_part}"
    if timestamp:
        base = f"{base}_{timestamp}"
    return f"{base}.xlsx"


def _safe_sheet_base(value: object) -> str:
    text = re.sub(r"[\\/*?:\[\]]", "", str(value or ""))
    text = " ".join(text.split()).strip(" '")
    return text or "Course"


def make_unique_sheet_names(courses: Iterable[str]) -> dict[str, str]:
    """Build valid, case-insensitively unique Excel sheet names."""
    result: dict[str, str] = {}
    used = {"summary"}

    for course in courses:
        base = _safe_sheet_base(course)
        candidate = base[:31]
        suffix_number = 2
        while candidate.casefold() in used:
            suffix = f" ({suffix_number})"
            candidate = f"{base[:31 - len(suffix)]}{suffix}"
            suffix_number += 1
        used.add(candidate.casefold())
        result[course] = candidate

    return result


def _autofit_columns(worksheet, skip_title_row: bool = False) -> None:
    for column_index, column_cells in enumerate(worksheet.columns, 1):
        max_length = 0
        for cell in column_cells:
            if skip_title_row and cell.row == 1:
                continue
            if cell.value is not None:
                max_length = max(max_length, len(str(cell.value)))
        worksheet.column_dimensions[get_column_letter(column_index)].width = min(
            max(max_length + 3, 10), 55
        )


def _style_detail_sheet(worksheet, course: str, row_count: int, column_count: int) -> None:
    worksheet.merge_cells(
        start_row=1, start_column=1, end_row=1, end_column=column_count
    )
    title_cell = worksheet.cell(row=1, column=1, value=f"Course Planner: {course}")
    title_cell.font = Font(size=16, bold=True)
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    worksheet.row_dimensions[1].height = 25

    header_fill = PatternFill("solid", fgColor="EDEDED")
    for cell in worksheet[3]:
        cell.font = Font(bold=True)
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")

    end_row = max(row_count + 3, 3)
    worksheet.auto_filter.ref = f"A3:{get_column_letter(column_count)}{end_row}"
    worksheet.freeze_panes = "A4"
    _autofit_columns(worksheet, skip_title_row=True)


def write_class_planner_workbook(
    path: str | Path, course_plans: Sequence[Mapping[str, object]]
) -> dict[str, str]:
    """Write Summary plus one detail sheet for every supplied course plan."""
    courses = [str(plan["course"]) for plan in course_plans]
    sheet_names = make_unique_sheet_names(courses)
    thin_gray = Side(style="thin", color="D9D9D9")
    table_border = Border(
        left=thin_gray, right=thin_gray, top=thin_gray, bottom=thin_gray
    )
    header_fill = PatternFill("solid", fgColor="EDEDED")

    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        # Create Summary first so it remains the first tab in the workbook.
        pd.DataFrame(columns=SUMMARY_COLUMNS).to_excel(
            writer, sheet_name="Summary", index=False, startrow=2
        )
        summary_ws = writer.sheets["Summary"]
        summary_ws.delete_rows(3)
        summary_ws.merge_cells("A1:D1")
        summary_title = summary_ws["A1"]
        summary_title.value = "CLASS PLANNER SUMMARY"
        summary_title.font = Font(size=18, bold=True)
        summary_title.alignment = Alignment(horizontal="center")
        summary_ws.row_dimensions[1].height = 28

        current_row = 3
        for plan in course_plans:
            course = str(plan["course"])
            detail = plan.get("detail")
            if not isinstance(detail, pd.DataFrame):
                detail = pd.DataFrame(columns=DETAIL_COLUMNS)
            detail = detail.reindex(columns=DETAIL_COLUMNS)

            summary = plan.get("summary")
            if not isinstance(summary, pd.DataFrame):
                summary = pd.DataFrame(columns=SUMMARY_COLUMNS)
            summary = summary.reindex(columns=SUMMARY_COLUMNS)

            summary_ws.merge_cells(
                start_row=current_row,
                start_column=1,
                end_row=current_row,
                end_column=4,
            )
            course_cell = summary_ws.cell(row=current_row, column=1, value=course)
            target_sheet = sheet_names[course]
            escaped_target = target_sheet.replace("'", "''")
            course_cell.hyperlink = f"#'{escaped_target}'!A1"
            course_cell.font = Font(size=14, bold=True, color="0563C1", underline="single")
            course_cell.fill = PatternFill("solid", fgColor="F5F5F5")
            course_cell.alignment = Alignment(vertical="center")
            summary_ws.row_dimensions[current_row].height = 22
            current_row += 1

            for column_index, heading in enumerate(SUMMARY_COLUMNS, 1):
                cell = summary_ws.cell(row=current_row, column=column_index, value=heading)
                cell.font = Font(bold=True)
                cell.fill = header_fill
                cell.border = table_border
            current_row += 1

            for row in summary.itertuples(index=False, name=None):
                for column_index, value in enumerate(row, 1):
                    cell = summary_ws.cell(
                        row=current_row, column=column_index, value=value
                    )
                    cell.border = table_border
                current_row += 1

            total_users = int(plan.get("total_users", len(detail)))
            total_label = summary_ws.cell(row=current_row, column=1, value="Course Total")
            total_label.font = Font(bold=True)
            total_value = summary_ws.cell(row=current_row, column=4, value=total_users)
            total_value.font = Font(bold=True)
            for column_index in range(1, 5):
                summary_ws.cell(row=current_row, column=column_index).border = table_border
            current_row += 3

            detail.to_excel(writer, sheet_name=target_sheet, startrow=2, index=False)
            _style_detail_sheet(
                writer.sheets[target_sheet], course, len(detail), len(DETAIL_COLUMNS)
            )

        summary_ws.freeze_panes = "A3"
        _autofit_columns(summary_ws)
        summary_ws.column_dimensions["A"].width = min(
            max(summary_ws.column_dimensions["A"].width, 24), 55
        )

    return sheet_names
