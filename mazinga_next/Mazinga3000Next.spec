# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path
from PyInstaller.utils.hooks import collect_data_files
from PyInstaller.utils.hooks.qt import pyside6_library_info

package = Path(SPECPATH).resolve()
root = package.parent
qml = package / "qml"
# Qt's QML hook collects the runtime imports and their plugins.
# Explicitly include our own QML sources and the generated icon.
datas = [(str(p), "mazinga_next/qml") for p in qml.iterdir() if p.is_file() and (p.suffix == ".qml" or p.name == "qmldir")]
datas += [(str(package / "build_assets" / "mazinga_next.ico"), "mazinga_next/build_assets")]
a = Analysis(
    [str(package / "main.py")],
    pathex=[str(root)],
    binaries=[],
    datas=datas,
    hiddenimports=["PySide6.QtQml","PySide6.QtQuick","PySide6.QtQuickControls2","PySide6.QtNetwork","openpyxl","xlrd","pyxlsb"],
    hookspath=[],
    excludes=["PyQt5","PyQt6","PySide2","tkinter","customtkinter"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,a.scripts,[],exclude_binaries=True,
    name="Mazinga3000Next",debug=False,strip=False,upx=False,
    console=False,disable_windowed_traceback=False,
    icon=str(package / "build_assets" / "mazinga_next.ico"),
    version=str(package / "windows_version.txt"),
)
coll = COLLECT(exe,a.binaries,a.datas,strip=False,upx=False,name="Mazinga3000Next")
