"""Run with python -m mazinga_next.main from the repository root."""
import sys
from pathlib import Path
import pandas as pd
from PySide6.QtCore import QObject, Property, Signal, Slot, QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from engine import MazingaEngine
from mazinga_next.dataset import DatasetController

class DemoController(QObject):
    changed = Signal()
    def __init__(self):
        super().__init__()
        self._result = "Demo dataset ready"
        self.engine = MazingaEngine()
        self.engine.df = pd.DataFrame([
            {"User ID": str(i), "Course": "Product Essentials",
             "Area": "Europe", "Region": "EMEA", "Language": "English"}
            for i in range(25)
        ])
    @Property(str, notify=changed)
    def result(self):
        return self._result
    @Slot(int)
    def calculate(self, capacity):
        if capacity < 1:
            self._result = "Capacity must be positive"
        else:
            users, sessions = self.engine.calculate_classes("Product Essentials", max_users=capacity)
            self._result = f"{users} assignments / {sessions} estimated classes"
        self.changed.emit()

def main():
    app = QGuiApplication(sys.argv)
    controller = DemoController()
    dataset = DatasetController()
    app.aboutToQuit.connect(dataset.shutdown)
    qml = QQmlApplicationEngine()
    qml.rootContext().setContextProperty("dataset", dataset)
    qml.rootContext().setContextProperty("backend", controller)
    qml.load(QUrl.fromLocalFile(str(Path(__file__).parent / "qml" / "Main.qml")))
    if not qml.rootObjects():
        return 1
    if "--smoke" in sys.argv:
        controller.calculate(12)
        assert controller.result == "25 assignments / 3 estimated classes"
        return 0
    return app.exec()

if __name__ == "__main__":
    sys.exit(main())
