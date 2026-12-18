# Alpha.7 Quality & Stability
Static audit of dataset, planning, network, system, startup and legacy engine. No legacy changes.
## Corrections
- Excel range rejects columns beyond XFD; sheet inspection closes ExcelFile deterministically.
- Invalid history records rejected; malformed numeric settings fall back to defaults; empty export folder rejected and missing folder falls back to home.
- Empty export destination rejected; missing report detected before opening.
- Shutdown waits for workers and drains queued controller events to retain completed export history. Requires Windows event-loop validation.
## Regression suite
Existing 11 tests plus 6 synthetic quality tests: import and legacy parity, invalid columns, corrupt workbook, atomic export failure, corrupt history, invalid capacity.
Run: python -m unittest discover -s mazinga_next -p "test_*.py"
Run: python -m mazinga_next.main --smoke
Tests authored, not executed in this environment. Previous 11 tests passed according to user Alpha 6 report.
## Performance and concurrency
Static assessment only: legacy melt scales with report rows times course columns; import worker keeps UI responsive but workbook sheet enumeration remains synchronous. Calculations use snapshots of engine reference and generation checks; exports use temporary files and atomic replacement. Simultaneous exports to same destination remain last-writer-wins; shutdown waits for active jobs. No timing or memory measurements obtained. Benchmark on representative sanitized workbook and Windows before beta. Legacy AUTO boundary behavior, UID normalization and pandas grouping semantics intentionally unchanged pending separate approval. UI-001 deferred.
## Release gate
Run all tests, compare real workbook output with legacy, test locked destination, reload during analysis, close during export, and record load time/peak memory. No beta readiness claim until verified.
