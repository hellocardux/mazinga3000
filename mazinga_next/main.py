import sys
from pathlib import Path
from PySide6.QtCore import QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from mazinga_next.dataset import DatasetController
from mazinga_next.planning import PlanningController
from mazinga_next.network import NetworkController

def main():
    app = QGuiApplication(sys.argv)
    dataset = DatasetController()
    planning = PlanningController(dataset)
    network = NetworkController(dataset)
    app.aboutToQuit.connect(network.shutdown)
    app.aboutToQuit.connect(planning.shutdown)
    app.aboutToQuit.connect(dataset.shutdown)
    qml = QQmlApplicationEngine()
    qml.rootContext().setContextProperty("dataset", dataset)
    qml.rootContext().setContextProperty("planning", planning)
    qml.rootContext().setContextProperty("network", network)
    qml.load(QUrl.fromLocalFile(str(Path(__file__).parent / "qml" / "Main.qml")))
    if not qml.rootObjects(): return 1
    if "--smoke" in sys.argv: return 0
    return app.exec()

if __name__ == "__main__":
    sys.exit(main())
