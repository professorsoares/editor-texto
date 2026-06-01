# -*- coding: utf-8 -*-
import os, sys
from PySide6 import QtWidgets, QtGui
from .config_store import ConfigStore
from .main_window import MainWindow
from .resources import apply_theme

def _set_appid():
    if sys.platform == 'win32':
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('EditorTexto.App.1')
        except (OSError, AttributeError):
            pass

def main():
    _set_appid()
    app = QtWidgets.QApplication(sys.argv)
    app.setApplicationName("EditorTexto")
    app.setOrganizationName("Projeto Bruno")
    icon_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'icons', 'app.ico')
    app_icon = QtGui.QIcon(icon_path) if os.path.exists(icon_path) else QtGui.QIcon()
    app.setWindowIcon(app_icon)
    cfg_path = os.path.join(os.path.dirname(__file__), '..', 'config.json')
    store = ConfigStore(cfg_path); store.load()
    apply_theme(app, store.data.get('ui', {}).get('theme', 'light'))
    win = MainWindow(store)
    win.setWindowIcon(app_icon)
    win.show()
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
