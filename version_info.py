"""Central application metadata and release history for Mazinga 3000."""

APP_NAME = "Mazinga 3000"
APP_VERSION = "2.5"
APP_EDITION = "Essential Edition"
APP_TITLE = f"{APP_NAME} {APP_VERSION} - {APP_EDITION}"

PRODUCT_CREDITS = (
    "Maserati Academy\n"
    "Massimo Cardolicchio\n"
    "massimo.cardolicchio@maserati.com"
)

VERSION_HISTORY = (
    {
        "version": "2.5",
        "label": "Current release",
        "changes": (
            "Multi-course selection and planning in Class Planner.",
            "Quick title search that preserves course selections across searches.",
            "A single Excel workbook with Summary and linked course-detail sheets.",
            "Optional report-author prefix for Class Planner exports.",
            "Optional course name in Role Analytics export filenames.",
            "Dedicated Info & Version page with release history.",
        ),
    },
    {
        "version": "2.0",
        "label": "Baseline",
        "changes": (
            "Training Gap report import with configurable Excel source parameters.",
            "Single-course Class Planner with geography and language filters.",
            "Role Analytics & Distribution with role, area and region filters.",
            "Mapped languages and email addresses through ReportOpsEngine.xlsx.",
            "Formatted Excel exports with user lists, summaries and AutoFilters.",
        ),
    },
)
