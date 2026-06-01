# -*- coding: utf-8 -*-
import os
from PySide6 import QtGui, QtWidgets

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ASSETS_DIR = os.path.join(BASE_DIR, 'assets')
ICONS_DIR = os.path.join(ASSETS_DIR, 'icons')

def icon(path: str) -> QtGui.QIcon:
    p = path if os.path.isabs(path) else os.path.join(ICONS_DIR, os.path.basename(path))
    return QtGui.QIcon(p)

def info(parent, msg: str):
    QtWidgets.QMessageBox.information(parent, 'Informação', msg)

def error(parent, msg: str):
    QtWidgets.QMessageBox.critical(parent, 'Erro', msg)

def apply_theme(app: QtWidgets.QApplication, theme: str):
    if theme == 'dark':
        app.setStyleSheet('''
            QMainWindow, QWidget { background: #1E1E1E; color: #E0E0E0; }
            QPlainTextEdit, QLineEdit, QTextEdit { background: #252526; color: #e0e0e0; border: 1px solid #3C3C3C; }
            QMenuBar, QMenu { background: #2D2D30; color: #E0E0E0; }
            QToolBar { background: #2D2D30; border: none; }
            QPushButton { background: #2D2D30; color: #E0E0E0; border: 1px solid #3C3C3C; padding: 4px 8px; }
            QStatusBar { background: #2D2D30; color: #C0C0C0; }
        ''')
    else:
        app.setStyleSheet('''
            QMenu {
                background: #2D2D30;
                color: #FFFFFF;
                border: 1px solid #555555;
            }
            QMenu::item:selected {
                background: #094771;
            }
            QMenu::separator {
                height: 1px;
                background: #555555;
                margin: 3px 8px;
            }
        ''')
