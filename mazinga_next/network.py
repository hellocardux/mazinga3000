from pathlib import Path
from datetime import datetime
import os
import tempfile
import pandas as pd
from openpyxl.utils import get_column_letter
from PySide6.QtCore import QObject, Signal, Slot, Property, QUrl
from PySide6.QtGui import QDesktopServices
from excel_exporter import build_role_export_filename
from mazinga_next.planning import Worker

from mazinga_next.export_info import snapshot, selection, append_info

def analyze(engine, roles, areas, regions, capacity):
    if not roles or capacity < 1:
        raise ValueError("Select at least one role and a positive capacity.")
    tables = engine.calculate_role_distribution(roles, areas, regions, capacity)
    summary, languages, areas_table, users = tables
    if users is None:
        return None, dict(population=0, roles=[], languages=[], areas=[], language_sessions=0, area_sessions=0)
    def distribution(frame, key):
        return [dict(name=str(row[key]), count=int(row["Users"]), sessions=int(row["Sessions"])) for _,row in frame.iterrows()]
    counts = users["Role"].value_counts()
    return tables, dict(population=int(users["User ID"].nunique()),
        roles=[dict(name=str(r), count=int(counts.get(r,0)), sessions=0) for r in roles],
        languages=distribution(languages,"Language"), areas=distribution(areas_table,"Area"),
        language_sessions=int(languages["Sessions"].sum()), area_sessions=int(areas_table["Sessions"].sum()))

def export_network(path, tables, metadata=None, results=None, course=""):
    if not path: raise ValueError("Choose a local destination.")
    path = Path(path)
    if path.suffix.lower() != ".xlsx": raise ValueError("Choose an .xlsx file.")
    fd, temp = tempfile.mkstemp(suffix=".xlsx", dir=path.parent)
    os.close(fd)
    try:
        with pd.ExcelWriter(temp, engine="openpyxl") as writer:
            for name, frame in zip(("Summary","By_Language","By_Area","User_List"),tables):
                frame.to_excel(writer,sheet_name=name,index=False)
                ws=writer.sheets[name]
                for i,col in enumerate(ws.columns,1):
                    ws.column_dimensions[get_column_letter(i)].width=max((len(str(c.value)) for c in col if c.value),default=0)+3
                ws.auto_filter.ref=f"A1:{get_column_letter(ws.max_column)}{ws.max_row}"
        if metadata is not None:
            append_info(temp, "Network Analysis", metadata, results, "Course name (filename only)", course)
        os.replace(temp,path)
    finally:
        if os.path.exists(temp): os.unlink(temp)
    return str(path)

class NetworkController(QObject):
    exported = Signal(str)
    changed=Signal()
    sourceChanged=Signal()
    def __init__(self,dataset):
        super().__init__()
        self.dataset=dataset
        self._source=dataset.engine
        self._thread=None
        self._busy=False
        self._generation=0
        self._tables=None
        self._summary={}
        self._error=""
        self._path=""
        dataset.changed.connect(self.sync)
    @Slot()
    def sync(self):
        if self._source is not self.dataset.engine:
            self._source=self.dataset.engine
            self.invalidate()
            self.sourceChanged.emit()
    @Property("QStringList",notify=sourceChanged)
    def roles(self): return [str(x) for x in self._source.roles_list] if self._source else []
    @Property("QStringList",notify=sourceChanged)
    def areas(self): return [str(x) for x in self._source.areas_list] if self._source else []
    @Property("QStringList",notify=sourceChanged)
    def regions(self): return [str(x) for x in self._source.regions_list] if self._source else []
    @Property(bool,notify=changed)
    def busy(self): return self._busy
    @Property(bool,notify=changed)
    def valid(self): return self._tables is not None
    @Property("QVariantMap",notify=changed)
    def summary(self): return self._summary
    @Property(str,notify=changed)
    def error(self): return self._error
    @Property(str,notify=changed)
    def path(self): return self._path
    @Slot()
    def invalidate(self):
        self._metadata=None
        self._generation+=1
        self._tables,self._summary,self._error,self._path=None,{},"",""
        self.changed.emit()
    def start(self,fn,kind):
        self._busy=True
        self._error=""
        self._kind=kind
        self._job_generation=self._generation
        self._thread=Worker(fn,self)
        self._thread.success.connect(self.complete)
        self._thread.failure.connect(self.fail)
        self._thread.finished.connect(self.finish)
        self.changed.emit()
        self._thread.start()
    @Slot("QStringList","QStringList","QStringList",int)
    def calculate(self,roles,areas,regions,capacity):
        if self._busy or self.dataset.busy or not self._source: return
        self.invalidate()
        engine=self._source
        def resolve(values,options):
            lookup={str(v):v for v in options}
            return [lookup[v] for v in values if v in lookup]
        r=resolve(roles,engine.roles_list)
        a=resolve(areas,engine.areas_list)
        g=resolve(regions,engine.regions_list)
        self._metadata=snapshot(self.dataset.summary, {"Selected roles": selection(r), "Areas": selection(a), "Regions": selection(g), "Geography rule": "Area OR region; both empty means all", "Max users per session": capacity})
        self.start(lambda: analyze(engine,r,a,g,capacity),"calculate")
    @Slot(str,result=str)
    def filename(self,course):
        return build_role_export_filename(course,datetime.now().strftime("%Y%m%d_%H%M%S"))
    @Slot(QUrl,str)
    def export(self,url,course):
        if self._busy or self.dataset.busy or not self.valid: return
        tables=self._tables
        path=url.toLocalFile()
        metadata=self._metadata
        results={"Population analyzed":self._summary["population"],"Sessions by language":self._summary["language_sessions"],"Sessions by area":self._summary["area_sessions"]}
        self.start(lambda: export_network(path,tables,metadata,results,course),"export")
    @Slot(object)
    def complete(self,result):
        if self._kind == 'export': self.exported.emit(result)
        if self._generation!=self._job_generation: return
        if self._kind=="calculate": self._tables,self._summary=result
        else: self._path=result
        self.changed.emit()
    @Slot(str)
    def fail(self,error):
        if self._generation==self._job_generation:
            self._error=error
            self.changed.emit()
    @Slot()
    def finish(self):
        self._busy=False
        self._thread.deleteLater()
        self._thread=None
        self.changed.emit()
    @Slot()
    def open_report(self):
        if self._path and (not Path(self._path).is_file() or not QDesktopServices.openUrl(QUrl.fromLocalFile(self._path))):
            self._error="Could not open report."
            self.changed.emit()
    @Slot()
    def shutdown(self):
        if self._thread:
            self._thread.wait()
            from PySide6.QtCore import QCoreApplication
            QCoreApplication.sendPostedEvents(self, 0)
