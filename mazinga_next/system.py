import json
from pathlib import Path
from datetime import datetime
from PySide6.QtCore import QObject, Signal, Slot, Property, QSettings, QUrl
from PySide6.QtGui import QDesktopServices

class SystemController(QObject):
    changed=Signal()
    def __init__(self, settings=None):
        super().__init__()
        self.settings=settings if settings is not None else QSettings("Mazinga","Next")
        self._error=""
        try:
            self._rows=json.loads(self.settings.value("reports","[]"))
            if not isinstance(self._rows,list) or any(not isinstance(r,dict) or any(not isinstance(r.get(k),str) for k in ("path","name","kind","date")) for r in self._rows): raise ValueError("Invalid history")
        except (ValueError,TypeError):
            self._rows=[]
            self._error="Report history could not be read."
    @Property(str,notify=changed)
    def error(self): return self._error
    @Property("QVariantList",notify=changed)
    def reports(self):
        return [dict(r,exists=Path(r["path"]).is_file()) for r in self._rows]
    @Property("QVariantMap",notify=changed)
    def preferences(self):
        defaults=dict(folder=str(Path.home()),classCapacity=12,networkCapacity=80,header=4,first="K",last="AUTO")
        result = {}
        for k,v in defaults.items():
            try:
                value = self.settings.value("preferences/"+k,v,type=type(v))
                result[k] = value if not isinstance(v,int) or 1 <= value <= (1000 if k=="header" else 100000) else v
            except (TypeError,ValueError,OverflowError):
                result[k] = v
        return result
    def persist(self):
        self.settings.setValue("reports",json.dumps(self._rows))
        self.settings.sync()
        if self.settings.status()!=QSettings.Status.NoError:
            self._error="Could not save local report history."
        self.changed.emit()
    @Slot(str,str)
    def record(self,path,kind):
        if not path: return
        p=str(Path(path).resolve())
        self._rows=[r for r in self._rows if r["path"]!=p]
        self._rows.insert(0,dict(path=p,name=Path(p).name,kind=kind,date=datetime.now().isoformat(timespec="seconds")))
        self.persist()
    @Slot(str)
    def remove(self,path):
        self._rows=[r for r in self._rows if r["path"]!=path]
        self.persist()
    @Slot()
    def refresh(self): self.changed.emit()
    @Slot(str,bool)
    def open(self,path,folder):
        p=Path(path)
        target=p.parent if folder else p
        self._error=""
        if not (target.is_dir() if folder else target.is_file()):
            self._error="File or folder is missing."
        elif not QDesktopServices.openUrl(QUrl.fromLocalFile(str(target))):
            self._error="Could not open file or folder."
        self.changed.emit()
    @Slot(str,int,int,int,str,str)
    def save(self,folder,classes,network,header,first,last):
        import re
        from openpyxl.utils.cell import column_index_from_string
        first,last=first.strip().upper(),last.strip().upper()
        self._error=""
        if not folder.strip() or not Path(folder).is_dir() or min(classes,network,header)<1 or not re.fullmatch("[A-Z]{1,3}",first) or not re.fullmatch("AUTO|[A-Z]{1,3}",last):
            self._error="Invalid folder or import settings."
        elif column_index_from_string(first)>16384 or (last!="AUTO" and not column_index_from_string(first)<=column_index_from_string(last)<=16384):
            self._error="Invalid Excel column range."
        else:
            for k,v in dict(folder=folder,classCapacity=classes,networkCapacity=network,header=header,first=first,last=last).items():
                self.settings.setValue("preferences/"+k,v)
            self.settings.sync()
            if self.settings.status()!=QSettings.Status.NoError: self._error="Could not save preferences."
        self.changed.emit()
    @Slot(QUrl,result=str)
    def local_path(self,url): return url.toLocalFile()
    @Slot(str,result=QUrl)
    def destination(self,name):
        folder = Path(self.preferences["folder"])
        if not folder.is_dir(): folder = Path.home()
        return QUrl.fromLocalFile(str(folder/Path(name).name))
