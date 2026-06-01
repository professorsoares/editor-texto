# -*- coding: utf-8 -*-
import os
from PySide6 import QtGui, QtWidgets
from .find_replace import FindReplaceDialog
from .settings_dialog import SettingsDialog
from .resources import info, error

class Actions:
    def __init__(self, main_window): self.win = main_window
    def _current(self): return self.win.current_editor()
    def new_file(self): self.win.new_tab()
    def open_file(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self.win, 'Abrir arquivo', '', 'Texto (*.txt);;Todos (*.*)')
        if not path: return
        try:
            with open(path, 'r', encoding='utf-8') as f: text = f.read()
        except Exception as ex:
            error(self.win, f'Erro ao abrir: {ex}'); return
        self.win.new_tab(path=path, text=text)
    def save_file(self):
        ed = self._current();
        if not ed: return
        path = getattr(ed, '_path', None)
        if path is None: return self.save_file_as()
        try:
            with open(path, 'w', encoding='utf-8') as f: f.write(ed.toPlainText())
            ed.set_modified(False); info(self.win, 'Arquivo salvo.'); self.win.update_status()
        except Exception as ex:
            error(self.win, f'Erro ao salvar: {ex}')
    def save_file_as(self):
        ed = self._current();
        if not ed: return
        path, _ = QtWidgets.QFileDialog.getSaveFileName(self.win, 'Salvar como', '', 'Texto (*.txt);;Todos (*.*)')
        if not path: return
        ed._path = path; self.save_file()
    def find(self):
        dlg = FindReplaceDialog(self.win, for_replace=False); self._wire_find_replace(dlg); dlg.exec()
    def replace(self):
        dlg = FindReplaceDialog(self.win, for_replace=True); self._wire_find_replace(dlg); dlg.exec()
    def _wire_find_replace(self, dlg: FindReplaceDialog):
        ed = self._current();
        if not ed: return
        def do_find_next():
            flags = QtGui.QTextDocument.FindFlag(0)
            if dlg.chk_case.isChecked(): flags |= QtGui.QTextDocument.FindCaseSensitively
            text = dlg.txt_find.text()
            if not ed.find(text, flags):
                c = ed.textCursor(); c.movePosition(QtGui.QTextCursor.Start); ed.setTextCursor(c); ed.find(text, flags)
        def do_replace():
            cur = ed.textCursor();
            if cur.hasSelection(): cur.insertText(dlg.txt_replace.text()); ed.setTextCursor(cur)
            do_find_next()
        def do_replace_all():
            text = dlg.txt_find.text(); repl = dlg.txt_replace.text()
            if not text: return
            content = ed.toPlainText(); content = content.replace(text, repl); ed.setPlainText(content)
        dlg.btn_find_next.clicked.connect(do_find_next)
        dlg.btn_replace.clicked.connect(do_replace)
        dlg.btn_replace_all.clicked.connect(do_replace_all)
    def open_settings(self):
        dlg = SettingsDialog(self.win, self.win.store)
        if dlg.exec() == QtWidgets.QDialog.Accepted: self.win.reload_from_config()
