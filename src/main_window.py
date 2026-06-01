# -*- coding: utf-8 -*-
from PySide6 import QtCore, QtGui, QtWidgets
from .editor_widget import EditorWidget
from .actions import Actions
from .resources import icon
from .toolbars import ToolbarsBuilder
from .macro_engine import MacroEngine
from .macro_sidebar import MacroSidebar
from .macro_editor_dialog import MacroEditorDialog
import os

class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, store):
        super().__init__()
        self.setWindowTitle('EditorTexto')
        self.resize(1100, 750)
        self.store = store
        self.tabs = QtWidgets.QTabWidget(self); self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab); self.tabs.currentChanged.connect(self.update_status)
        self.setCentralWidget(self.tabs)
        self.status = self.statusBar(); self._cursor_label = QtWidgets.QLabel('Ln 1, Col 1'); self.status.addPermanentWidget(self._cursor_label)
        self.engine = MacroEngine(timeout_sec=3.0)
        self.macroSidebar = MacroSidebar(self)
        self.addDockWidget(QtCore.Qt.LeftDockWidgetArea, self.macroSidebar)
        self._build_menus(); self.tb_builder = ToolbarsBuilder(self); self.reload_from_config()
        self.logDock = QtWidgets.QDockWidget('Logs de macros', self); self.logView = QtWidgets.QPlainTextEdit(); self.logView.setReadOnly(True)
        self.logDock.setWidget(self.logView); self.addDockWidget(QtCore.Qt.RightDockWidgetArea, self.logDock)
        self.macroSidebar.run_macro.connect(self._run_macro_from_sidebar)
        self.macroSidebar.edit_macro.connect(self._open_macro_editor)
        self.macroSidebar.delete_macro_requested.connect(self._delete_macro)
        self.macroSidebar.new_macro_requested.connect(self._new_macro)
        self.new_tab()
    def current_editor(self) -> EditorWidget:
        w = self.tabs.currentWidget(); return w if isinstance(w, EditorWidget) else None
    def title_for_path(self, path: str | None): return os.path.basename(path) if path else 'Sem nome'
    def update_tab_title(self, ed):
        idx = self.tabs.indexOf(ed)
        if idx >= 0:
            path = getattr(ed, '_path', None)
            title = self.title_for_path(path)
            if ed.is_modified(): title += ' *'
            self.tabs.setTabText(idx, title)
    def new_tab(self, path: str | None = None, text: str = ''):
        ed_cfg = self.store.get_editor() if hasattr(self.store, 'get_editor') else self.store.data.get('editor', {})
        ed = EditorWidget(self, show_line_numbers=bool(ed_cfg.get('show_line_numbers', True)))
        font = QtGui.QFont(ed_cfg.get('font_family','Consolas'), int(ed_cfg.get('font_size',12)))
        ed.setFont(font); ed.setLineWrapMode(QtWidgets.QPlainTextEdit.WidgetWidth if ed_cfg.get('word_wrap', True) else QtWidgets.QPlainTextEdit.NoWrap)
        ed.cursorInfoChanged.connect(lambda ln, col: self._cursor_label.setText(f'Ln {ln}, Col {col}'))
        ed.document().modificationChanged.connect(lambda ch: self.update_tab_title(ed))
        ed.setPlainText(text); ed.set_modified(False)
        idx = self.tabs.addTab(ed, self.title_for_path(path)); self.tabs.setCurrentIndex(idx); ed._path = path; self.update_status()
    def close_tab(self, index: int):
        ed = self.tabs.widget(index)
        if ed and ed.is_modified():
            ret = QtWidgets.QMessageBox.question(self, 'Descartar alterações?', 'O documento possui alterações. Deseja descartar?')
            if ret != QtWidgets.QMessageBox.Yes: return
        self.tabs.removeTab(index)
        if self.tabs.count() == 0: self.new_tab()
    def _build_menus(self):
        menubar = self.menuBar(); m_arq = menubar.addMenu('Arquivo')
        act_new = QtGui.QAction(icon('new.png'), 'Novo', self); act_new.setShortcut(QtGui.QKeySequence('Ctrl+N'))
        act_open = QtGui.QAction(icon('open.png'), 'Abrir', self); act_open.setShortcut(QtGui.QKeySequence('Ctrl+O'))
        act_save = QtGui.QAction(icon('save.png'), 'Salvar', self); act_save.setShortcut(QtGui.QKeySequence('Ctrl+S'))
        act_save_as = QtGui.QAction('Salvar como', self); act_cfg = QtGui.QAction(icon('settings.png'), 'Configurações', self)
        act_new.triggered.connect(lambda: self.actions.new_file()); act_open.triggered.connect(lambda: self.actions.open_file())
        act_save.triggered.connect(lambda: self.actions.save_file()); act_save_as.triggered.connect(lambda: self.actions.save_file_as())
        act_cfg.triggered.connect(lambda: self.actions.open_settings())
        m_arq.addAction(act_new); m_arq.addAction(act_open); m_arq.addAction(act_save); m_arq.addAction(act_save_as); m_arq.addSeparator(); m_arq.addAction(act_cfg)
        m_edit = menubar.addMenu('Editar')
        act_find = QtGui.QAction(icon('find.png'), 'Localizar', self); act_find.setShortcut(QtGui.QKeySequence('Ctrl+F'))
        act_replace = QtGui.QAction(icon('replace.png'), 'Substituir', self); act_replace.setShortcut(QtGui.QKeySequence('Ctrl+H'))
        act_find.triggered.connect(lambda: self.actions.find()); act_replace.triggered.connect(lambda: self.actions.replace())
        m_edit.addAction(act_find); m_edit.addAction(act_replace)
        m_macros = menubar.addMenu('Macros')
        self._act_toggle_sidebar = QtGui.QAction('Mostrar painel de macros', self)
        self._act_toggle_sidebar.setCheckable(True); self._act_toggle_sidebar.setChecked(True)
        self._act_toggle_sidebar.triggered.connect(lambda checked: self.macroSidebar.setVisible(checked))
        self.macroSidebar.visibilityChanged.connect(self._act_toggle_sidebar.setChecked)
        act_new_macro = QtGui.QAction('Nova macro...', self)
        act_new_macro.triggered.connect(lambda: self._new_macro(''))
        m_macros.addAction(self._act_toggle_sidebar); m_macros.addSeparator(); m_macros.addAction(act_new_macro)
        self._action_registry = {'open_new_tab': lambda: self.actions.new_file(), 'open_file': lambda: self.actions.open_file(), 'save_file': lambda: self.actions.save_file(), 'find': lambda: self.actions.find(), 'replace': lambda: self.actions.replace()}
        self.actions = Actions(self)
    def reload_from_config(self):
        self.tb_builder.build(self.store.data)
        self.macroSidebar.load_groups(self.store.get_macro_groups())
    def update_status(self):
        ed = self.current_editor(); path = getattr(ed, '_path', None) if ed else None; mod = '*' if ed and ed.is_modified() else ''
        self.status.showMessage(f"Arquivo: {path or '(sem nome)'} {mod}")
    def run_button_macro(self, btn_cfg):
        ed = self.current_editor();
        if not ed: return
        c = ed.textCursor(); snapshot = {'text': ed.toPlainText(), 'selection': c.selectedText(), 'cursor_pos': c.position(), 'clipboard': QtWidgets.QApplication.clipboard().text(), 'path': getattr(ed, '_path', None)}
        code = btn_cfg.get('macro_code',''); allow_os = bool(btn_cfg.get('allow_os', False)); allow = ['re','math','random','datetime','time'] + (['os'] if allow_os else [])
        res = self.engine.run(code, snapshot, allow)
        if res.ops:
            for op, arg in res.ops:
                if op == 'set_text': ed.setPlainText(arg)
                elif op == 'replace_selection': ed.textCursor().insertText(arg)
                elif op == 'insert_text': ed.insertPlainText(arg)
                elif op == 'set_cursor_pos': cur = ed.textCursor(); cur.setPosition(int(arg)); ed.setTextCursor(cur)
                elif op == 'clipboard_set': QtWidgets.QApplication.clipboard().setText(str(arg))
            ed.set_modified(True)
        if res.output.strip(): self.logView.appendPlainText(res.output.strip())
        if not res.ok:
            self.logView.appendPlainText('[ERRO]\n' + res.error)
            QtWidgets.QMessageBox.critical(self, 'Erro na macro', res.error)
    def _trigger_action(self, name: str):
        fn = self._action_registry.get(name)
        if fn: fn()

    def _run_macro_from_sidebar(self, macro: dict):
        self.run_button_macro(macro)

    def _open_macro_editor(self, macro: dict):
        groups = self.store.get_macro_groups()
        if not groups:
            QtWidgets.QMessageBox.information(self, 'Macros', 'Nenhum grupo de macros configurado.')
            return
        dlg = MacroEditorDialog(
            self, macro, groups,
            run_fn=lambda code: self.run_button_macro({'macro_code': code}),
            default_group_id=macro.get('_group_id', ''),
        )
        dlg.saved.connect(self._save_macro)
        dlg.exec()

    def _new_macro(self, group_id: str):
        groups = self.store.get_macro_groups()
        if not groups:
            QtWidgets.QMessageBox.information(self, 'Macros', 'Nenhum grupo de macros configurado.')
            return
        dlg = MacroEditorDialog(
            self, None, groups,
            run_fn=lambda code: self.run_button_macro({'macro_code': code}),
            default_group_id=group_id,
        )
        dlg.saved.connect(self._save_macro)
        dlg.exec()

    def _save_macro(self, macro: dict):
        self.store.save_macro(macro)
        self.macroSidebar.load_groups(self.store.get_macro_groups())

    def _delete_macro(self, macro_id: str):
        self.store.delete_macro(macro_id)
        self.macroSidebar.load_groups(self.store.get_macro_groups())
