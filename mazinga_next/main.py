import sys
from pathlib import Path
from PySide6.QtCore import QUrl
from PySide6.QtGui import QGuiApplication, QIcon
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle
from mazinga_next.dataset import DatasetController
from mazinga_next.planning import PlanningController
from mazinga_next.network import NetworkController

from mazinga_next.system import SystemController

def main():
    app = QGuiApplication(sys.argv)
    app.setApplicationName('Mazinga 3000 Next')
    app.setApplicationVersion('3.0.0-beta.1')
    package_dir = Path(__file__).resolve().parent
    if getattr(sys, 'frozen', False):
        package_dir = Path(sys._MEIPASS) / 'mazinga_next'
    icon = package_dir / 'build_assets' / 'mazinga_next.ico'
    if icon.is_file(): app.setWindowIcon(QIcon(str(icon)))
    system = SystemController()
    dataset = DatasetController()
    planning = PlanningController(dataset)
    network = NetworkController(dataset)
    planning.exported.connect(lambda path: system.record(path, 'Class Planning'))
    network.exported.connect(lambda path: system.record(path, 'Network Analysis'))
    def shutdown():
        network.shutdown()
        planning.shutdown()
        dataset.shutdown()
    app.aboutToQuit.connect(shutdown)
    QQuickStyle.setStyle("Basic")
    qml = QQmlApplicationEngine()
    qml.rootContext().setContextProperty("system", system)
    qml.rootContext().setContextProperty("dataset", dataset)
    qml.rootContext().setContextProperty("planning", planning)
    qml.rootContext().setContextProperty("network", network)
    qml.load(QUrl.fromLocalFile(str(package_dir / "qml" / "Main.qml")))
    if not qml.rootObjects(): return 1
    if "--smoke" in sys.argv: return 0
    return app.exec()

if __name__ == "__main__":
    sys.exit(main())
