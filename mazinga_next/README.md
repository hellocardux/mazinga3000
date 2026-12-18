# Mazinga Next 3.0.0-alpha.2 — Application shell

Run from repository root with the existing alpha.1 environment:
```bat
git pull --ff-only origin feature/mazinga-next
.venv-next\Scripts\python -m mazinga_next.main
.venv-next\Scripts\python -m mazinga_next.main --smoke
```

Figma reference: https://www.figma.com/design/PlPISEcga7CWI59x9u0TEp?node-id=9-200

Seven navigation destinations, grouped sidebar, floating command bar and footer, reusable theme, cards, buttons, KPI tiles, state panels, animated navigation. Overview is illustrative (2480/846/38); Class Planning uses a separate synthetic 25-assignment fixture and the unchanged legacy engine. The three wizard steps are a shell; no export is performed. Preferences exposes simulated loading/error/success/empty states. Other sections are placeholders pending phase 4. No real data is loaded. Inter is used if installed, otherwise Segoe UI. Shadows use QtQuick.Effects; translucent surfaces approximate the design without true backdrop blur.

## Validation checklist
- Run smoke test (expected exit code 0; 25 assignments / 3 estimated classes at capacity 12).
- Navigate all seven sections and both Overview shortcuts.
- Check Class Planning capacities 1, 8, 12, 25 and back/forward.
- Preview all four application states from Preferences; dismiss each.
- Resize between 1100x700 and 1440x900, check scrolling, keyboard focus, shadows and text.
- Compare Overview against Figma reference.
- Confirm legacy app and engine remain unchanged.

Alpha.1 was successfully tested by the user. Alpha.2 has not been executed or visually compared at runtime in this development environment. Windows packaging and real-data regression remain pending.

## Alpha.3 — Data Hub & Overview
Real Excel import via unchanged MazingaEngine, QThread worker, atomic dataset replacement, local QSettings mapping path, sheet selection and dynamic unique-user KPIs. Region counts are unique within each region and may overlap across regions. Class Planning remains a separate synthetic demo pending 4.2. Workbook sheet discovery is synchronous. Run pip install -r mazinga_next/requirements.txt before starting. Test valid import, invalid header, invalid mapping, reload and zero-gap workbook; compare with legacy. Runtime not yet verified.

## Backlog
UI-001: backdrop blur fidelity — translucent overlay rather than actual background blur. User reported in alpha.2 Windows test. Target: visual refinement before beta.

## Alpha.4 — Class Planning
Real active dataset, searchable multi-selection, optional geography/language filters (empty = all), per-course estimates, unique staff vs assignments, breakdown, asynchronous calculation/export, original workbook writer and optional author. Changing filters or replacing the dataset invalidates results. Export includes participant sheets, not a second workbook. Smoke now checks QML startup only. Figma Starter rate limit prevented fresh visual inspection; existing approved layout used. Runtime and real workbook parity pending Windows validation. Run python -m unittest mazinga_next.test_planning and python -m mazinga_next.main --smoke. Check multi-course, overlapping area/region, no demand, invalidation, export and opening file. UI-001 remains open.

## Alpha.5 — Network Analysis
Uses original calculate_role_distribution with row-level role filtering, OR geography, then UID deduplication. Role chart attributes each user to first matching role; language and area session estimates are alternatives. Default capacity 80. Optional course name affects filename only. Four legacy Excel sheets and autofilters/column widths preserved; atomic background export. Filters and dataset changes invalidate results; stale worker results discarded. No new dependencies. Figma Starter limit prevented fresh visual comparison. Windows runtime and real-data parity pending. Run python -m unittest mazinga_next.test_network mazinga_next.test_planning and python -m mazinga_next.main --smoke. Check multi-role, geography overlap, empty results, capacity, four sheets, open report, reload invalidation. UI-001 remains open.

## Alpha.6 — Report Center & System
Local QSettings history records successful exports from both controllers, including path, type and timestamp. Search by name/path/date, filter by type, refresh missing-file status, open file/folder and remove metadata only. Existing pre-alpha.6 exports are not automatically indexed. Preferences persist export folder, capacities and import defaults; restart to reliably apply defaults to edited controls. Help includes workflow, credits and release history. No new dependencies. Figma Starter limit prevented fresh visual comparison. UI-001 remains open. Run python -m unittest mazinga_next.test_system mazinga_next.test_network mazinga_next.test_planning and python -m mazinga_next.main --smoke. Runtime tests pending Windows. History is local metadata, not encrypted; do not put sensitive data in filenames.

## Beta.1 Windows distribution
See [RELEASE_BETA.md](RELEASE_BETA.md). Run `mazinga_next\\build_windows.bat` from a Windows checkout. Build outputs `dist-next` and `build-next` must not be committed. No company workbooks or settings are bundled. UI-001 accepted by user. Packaged build not yet executed.

### Export provenance (Beta 1)
Both UI exports append Export_Info as the last worksheet, with source basenames, loaded import settings, calculation snapshot, optional author/course label, local export timestamp with UTC offset, and result totals. No full source paths. Existing sheets preserved except a conflicting course tab is renamed and its Summary link updated. Metadata is written before atomic replacement; failure leaves the existing destination intact. Two additional tests bring the suite to 19. Run unittest discovery before building. Tests not executed in assistant environment.
