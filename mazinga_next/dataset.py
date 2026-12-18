from pathlib import Path
from datetime import datetime
import re
import pandas as pd
from PySide6.QtCore import QObject, Signal, Slot, Property, QThread, QSettings, QUrl
from engine import MazingaEngine

def load_dataset(report, mapping, sheet, header, first, last):
    for path in (report, mapping):
        if not Path(path).is_file():
            raise ValueError("Select two existing Excel files.")
    first, last = first.strip().upper(), last.strip().upper()
    if header < 1 or not re.fullmatch(r"[A-Z]{1,3}", first) or not re.fullmatch(r"AUTO|[A-Z]{1,3}", last):
        raise ValueError("Invalid header or course columns.")
    from openpyxl.utils.cell import column_index_from_string
    if column_index_from_string(first) > 16384 or (last != "AUTO" and column_index_from_string(last) > 16384):
        raise ValueError("Excel columns must not exceed XFD.")
    if last != "AUTO" and column_index_from_string(last) < column_index_from_string(first):
        raise ValueError("Last course column precedes first.")
    candidate = MazingaEngine()
    candidate.mapping_path = mapping
    candidate.load_mapping_engine()
    if not candidate.dict_langs:
        raise ValueError("Reference mapping has no country/language entries.")
    candidate.load_report_data(report, sheet_name=sheet or 0, header_row=header,
                               course_start_col=first, course_end_col=last)
    if not candidate.courses_list:
        raise ValueError("No course columns detected.")
    population = int(candidate.df_users["User ID"].nunique())
    gaps = int(candidate.df["User ID"].nunique())
    regions = candidate.df.groupby("Region")["User ID"].nunique().sort_values(ascending=False)
    summary = dict(population=population, gaps=gaps, courses=len(candidate.courses_list),
                   percent=round(100*gaps/population, 1) if population else 0,
                   regions=[dict(name=str(k) or "Unspecified", count=int(v)) for k,v in regions.items()],
                   maximum=max(1, int(regions.max())) if len(regions) else 1,
                   report=Path(report).name, mapping=Path(mapping).name,
                   sheet=str(sheet or 0), header=header, first=first, last=last,
                   loaded=datetime.now().astimezone().isoformat(timespec="seconds"),
                   warning="" if candidate.dict_emails else "Email mapping missing or empty; check reference workbook.")
    return candidate, summary

class ImportThread(QThread):
    succeeded = Signal(object, object)
    failed = Signal(str)
    def __init__(self, args, parent=None):
        super().__init__(parent)
        self.args = args
    def run(self):
        try:
            engine, summary = load_dataset(*self.args)
            self.succeeded.emit(engine, summary)
        except Exception as exc:
            self.failed.emit(str(exc))

class DatasetController(QObject):
    changed = Signal()
    def __init__(self):
        super().__init__()
        self.settings = QSettings("Mazinga", "Next")
        self.engine = None
        self._summary = {}
        self._busy = False
        self._error = ""
        self._thread = None
        self._report = ""
        self._mapping = str(self.settings.value("mapping", "") or "")
        self._sheets = []
        self.discover()
    @Property(bool, notify=changed)
    def ready(self): return self.engine is not None
    @Property(bool, notify=changed)
    def busy(self): return self._busy
    @Property(str, notify=changed)
    def error(self): return self._error
    @Property("QVariantMap", notify=changed)
    def summary(self): return self._summary
    @Property(str, notify=changed)
    def report(self): return self._report
    @Property(str, notify=changed)
    def mapping(self): return self._mapping
    @Property("QStringList", notify=changed)
    def sheets(self): return self._sheets
    @Slot()
    def discover(self):
        if self._busy: return
        engine = MazingaEngine()
        mapping, report = engine.auto_discover_files()
        self._mapping = self._mapping or engine.mapping_path or mapping
        if not Path(self._mapping).is_file(): self._mapping = mapping
        if report: self.set_report(QUrl.fromLocalFile(report))
        self.changed.emit()
    @Slot(QUrl)
    def set_report(self, url):
        if self._busy: return
        self._report = url.toLocalFile()
        try:
            with pd.ExcelFile(self._report) as workbook:
                self._sheets = list(workbook.sheet_names)
        except Exception:
            self._sheets = []
        self._error = "" if self._sheets else "Could not read workbook sheets."
        self.changed.emit()
    @Slot(QUrl)
    def set_mapping(self, url):
        if self._busy: return
        self._mapping = url.toLocalFile()
        self.changed.emit()
    @Slot(str, int, str, str)
    def load(self, sheet, header, first, last):
        if self._busy: return
        self._busy, self._error = True, ""
        self.changed.emit()
        self._thread = ImportThread((self._report,self._mapping,sheet,header,first,last), self)
        self._thread.succeeded.connect(self._success)
        self._thread.failed.connect(self._failure)
        self._thread.finished.connect(self._finished)
        self._thread.start()
    @Slot(object, object)
    def _success(self, engine, summary):
        self.engine, self._summary = engine, summary
        self.settings.setValue("mapping", engine.mapping_path)
        self.changed.emit()
    @Slot(str)
    def _failure(self, message):
        self._error = message
        self.changed.emit()
    @Slot()
    def _finished(self):
        self._busy = False
        self._thread.deleteLater()
        self._thread = None
        self.changed.emit()
    @Slot()
    def shutdown(self):
        if self._thread is not None: self._thread.wait()
