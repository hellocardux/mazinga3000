from pathlib import Path
from datetime import datetime
import os
import tempfile
from PySide6.QtCore import QObject, Signal, Slot, Property, QThread, QUrl
from PySide6.QtGui import QDesktopServices
from excel_exporter import build_class_export_filename, write_class_planner_workbook

from mazinga_next.export_info import snapshot, selection, append_info

def calculate_plan(engine, courses, geographies, languages, capacity):
    if not courses or capacity < 1:
        raise ValueError("Select courses and a positive capacity.")
    plans = engine.build_course_plans(courses, geographies, languages, capacity)
    rows = []
    users = set()
    for p in plans:
        users.update(p["detail"]["User ID"])
        rows.append(dict(course=str(p["course"]), assignments=int(p["total_users"]),
                         sessions=int(p["num_classes"]),
                         breakdown=[dict(area=str(a), region=str(r), language=str(l), count=int(n))
                                    for a,r,l,n in p["summary"].itertuples(index=False,name=None)]))
    return plans, dict(rows=rows, unique=len(users), assignments=sum(p["total_users"] for p in plans),
                       sessions=sum(p["num_classes"] for p in plans))

def export_plan(path, plans, metadata=None, results=None, author=""):
    if not path: raise ValueError("Choose a local destination.")
    path = Path(path)
    if path.suffix.lower() != ".xlsx":
        raise ValueError("Choose an .xlsx file.")
    fd, temp = tempfile.mkstemp(suffix=".xlsx", dir=path.parent)
    os.close(fd)
    try:
        write_class_planner_workbook(temp, plans)
        if metadata is not None:
            append_info(temp, "Class Planning", metadata, results, "Author", author)
        os.replace(temp, path)
    finally:
        if os.path.exists(temp): os.unlink(temp)
    return str(path)

class Worker(QThread):
    success = Signal(object)
    failure = Signal(str)
    def __init__(self, fn, parent):
        super().__init__(parent)
        self.fn = fn
    def run(self):
        try: self.success.emit(self.fn())
        except Exception as exc: self.failure.emit(str(exc))

class PlanningController(QObject):
    exported = Signal(str)
    changed = Signal()
    sourceChanged = Signal()
    calculated = Signal()
    def __init__(self, dataset):
        super().__init__()
        self.dataset = dataset
        self._source = dataset.engine
        self._thread = None
        self._busy = False
        self._error = ""
        self._plans = []
        self._summary = {}
        self._path = ""
        self._generation = 0
        dataset.changed.connect(self.sync)
    @Slot()
    def sync(self):
        if self._source is not self.dataset.engine:
            self._source = self.dataset.engine
            self.invalidate()
            self.sourceChanged.emit()
    @Property("QStringList", notify=sourceChanged)
    def courses(self): return [str(c) for c in self._source.courses_list] if self._source else []
    @Property("QStringList", notify=sourceChanged)
    def geographies(self): return list(self._source.geography_list) if self._source else []
    @Property("QStringList", notify=sourceChanged)
    def languages(self): return [str(x) for x in self._source.languages_list] if self._source else []
    @Property(bool, notify=changed)
    def busy(self): return self._busy
    @Property(str, notify=changed)
    def error(self): return self._error
    @Property("QVariantMap", notify=changed)
    def summary(self): return self._summary
    @Property(bool, notify=changed)
    def valid(self): return bool(self._plans)
    @Property(str, notify=changed)
    def path(self): return self._path
    @Slot()
    def invalidate(self):
        self._metadata = None
        self._generation += 1
        self._plans, self._summary, self._path, self._error = [], {}, "", ""
        self.changed.emit()
    def start(self, fn, kind):
        self._busy = True
        self._error = ""
        self._kind = kind
        self._job_generation = self._generation
        self._thread = Worker(fn, self)
        self._thread.success.connect(self.complete)
        self._thread.failure.connect(self.fail)
        self._thread.finished.connect(self.finish)
        self.changed.emit()
        self._thread.start()
    @Slot("QStringList","QStringList","QStringList",int)
    def calculate(self, courses, geographies, languages, capacity):
        if self._busy or self.dataset.busy or not self._source: return
        self.invalidate()
        engine = self._source
        lookup = {str(c):c for c in engine.courses_list}
        selected = [lookup[c] for c in courses if c in lookup]
        self._metadata = snapshot(self.dataset.summary, {"Selected courses": selection(selected), "Geography": selection(geographies), "Languages": selection(languages), "Max users per class": capacity})
        self.start(lambda: calculate_plan(engine, selected, list(geographies), list(languages), capacity), "calculate")
    @Slot(result=str)
    def filename(self):
        return build_class_export_filename([str(p["course"]) for p in self._plans], timestamp=datetime.now().strftime("%Y%m%d_%H%M%S"))
    @Slot(str,result=str)
    def named_file(self, author):
        return build_class_export_filename([str(p["course"]) for p in self._plans], author, datetime.now().strftime("%Y%m%d_%H%M%S"))
    @Slot(QUrl, str)
    def export(self, url, author):
        if self._busy or self.dataset.busy or not self.valid: return
        plans = self._plans
        path = url.toLocalFile()
        metadata = self._metadata
        results = {"Unique participants": self._summary["unique"], "Training assignments": self._summary["assignments"], "Estimated classes": self._summary["sessions"]}
        self.start(lambda: export_plan(path, plans, metadata, results, author), "export")
    @Slot(object)
    def complete(self, result):
        if self._kind == 'export': self.exported.emit(result)
        if self._job_generation != self._generation: return
        if self._kind == "calculate":
            self._plans, self._summary = result
            self.calculated.emit()
        else: self._path = result
        self.changed.emit()
    @Slot(str)
    def fail(self, error):
        if self._job_generation == self._generation:
            self._error = error
            self.changed.emit()
    @Slot()
    def finish(self):
        self._busy = False
        self._thread.deleteLater()
        self._thread = None
        self.changed.emit()
    @Slot()
    def open_report(self):
        if self._path and (not Path(self._path).is_file() or not QDesktopServices.openUrl(QUrl.fromLocalFile(self._path))):
            self._error = "Could not open report."
            self.changed.emit()
    @Slot()
    def shutdown(self):
        if self._thread:
            self._thread.wait()
            from PySide6.QtCore import QCoreApplication
            QCoreApplication.sendPostedEvents(self, 0)
