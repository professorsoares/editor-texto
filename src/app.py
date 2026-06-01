# -*- coding: utf-8 -*-
import os, sys
from PySide6 import QtWidgets, QtGui
from .config_store import ConfigStore
from .main_window import MainWindow
from .resources import apply_theme

def main():
    app = QtWidgets.QApplication(sys.argv)
    app.setApplicationName("EditorTexto")
    app.setOrganizationName("Projeto Bruno")
    icon_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'icons', 'app.ico')
    if os.path.exists(icon_path):
        app.setWindowIcon(QtGui.QIcon(icon_path))
    cfg_path = os.path.join(os.path.dirname(__file__), '..', 'config.json')
    store = ConfigStore(cfg_path); store.load()
    apply_theme(app, store.data.get('ui', {}).get('theme', 'light'))
    win = MainWindow(store); win.show()
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
