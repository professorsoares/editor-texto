# -*- coding: utf-8 -*-
import uuid
from typing import Any, Callable, Dict, List, Optional
from PySide6 import QtCore, QtGui, QtWidgets

_API_HELP = (
    '<small>'
    '<b>editor</b>: get_text() &nbsp; set_text(t) &nbsp; get_selection() &nbsp; '
    'replace_selection(t) &nbsp; insert_text(t) &nbsp; get_cursor_pos() &nbsp; set_cursor_pos(n)'
    '&nbsp;|&nbsp;'
    '<b>app</b>: show_info(m) &nbsp; show_error(m) &nbsp; ask_input(prompt) &nbsp; trigger_action(name)'
    '</small>'
)


class MacroEditorDialog(QtWidgets.QDialog):
    saved = QtCore.Signal(dict)

    def __init__(
        self,
        parent,
        macro: Optional[Dict[str, Any]],
        groups: List[Dict[str, Any]],
        run_fn: Callable[[str], None],
        default_group_id: str = '',
    ):
        super().__init__(parent)
        self.setWindowTitle('Editor de Macro')
        self.resize(760, 560)
        self.setWindowFlags(self.windowFlags() | QtCore.Qt.WindowMaximizeButtonHint)
        self._macro = dict(macro) if macro else {}
        self._groups = groups
        self._run_fn = run_fn
        self._default_gid = default_group_id or (groups[0]['id'] if groups else '')
        self._build_ui()
        self._load()

    def _build_ui(self):
        root = QtWidgets.QVBoxLayout(self)

        form = QtWidgets.QFormLayout()
        form.setLabelAlignment(QtCore.Qt.AlignRight)
        self.txt_name = QtWidgets.QLineEdit()
        self.txt_shortcut = QtWidgets.QLineEdit()
        self.txt_shortcut.setPlaceholderText('ex: Ctrl+Alt+M')
        self.txt_shortcut.setMaximumWidth(200)
        self.cmb_group = QtWidgets.QComboBox()
        for g in self._groups:
            self.cmb_group.addItem(g.get('label', ''), g.get('id', ''))
        form.addRow('Nome:', self.txt_name)
        form.addRow('Atalho:', self.txt_shortcut)
        form.addRow('Grupo:', self.cmb_group)
        root.addLayout(form)

        root.addWidget(QtWidgets.QLabel('Código Python:'))

        self.code_edit = QtWidgets.QPlainTextEdit()
        self.code_edit.setFont(QtGui.QFont('Consolas', 11))
        self.code_edit.setTabStopDistance(
            4 * self.code_edit.fontMetrics().horizontalAdvance(' ')
        )
        root.addWidget(self.code_edit, 1)

        help_lbl = QtWidgets.QLabel(_API_HELP)
        help_lbl.setWordWrap(True)
        root.addWidget(help_lbl)

        btn_row = QtWidgets.QHBoxLayout()
        self.btn_test = QtWidgets.QPushButton('▶  Testar  (F5)')
        self.btn_test.setShortcut(QtGui.QKeySequence('F5'))
        self._status = QtWidgets.QLabel('')
        btns = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.Save | QtWidgets.QDialogButtonBox.Cancel
        )
        btn_row.addWidget(self.btn_test)
        btn_row.addWidget(self._status, 1)
        btn_row.addWidget(btns)
        root.addLayout(btn_row)

        self.btn_test.clicked.connect(self._test)
        btns.accepted.connect(self._save)
        btns.rejected.connect(self.reject)

    def _load(self):
        self.txt_name.setText(self._macro.get('label', ''))
        self.txt_shortcut.setText(self._macro.get('shortcut', ''))
        gid = self._macro.get('_group_id', '') or self._default_gid
        for i in range(self.cmb_group.count()):
            if self.cmb_group.itemData(i) == gid:
                self.cmb_group.setCurrentIndex(i)
                break
        self.code_edit.setPlainText(self._macro.get('macro_code', ''))
        self.txt_name.setFocus()

    def _test(self):
        code = self.code_edit.toPlainText().strip()
        if not code:
            return
        self._status.setText('executando...')
        QtWidgets.QApplication.processEvents()
        self._run_fn(code)
        self._status.setText('concluído')

    def _save(self):
        name = self.txt_name.text().strip()
        if not name:
            QtWidgets.QMessageBox.warning(self, 'Aviso', 'Informe um nome para a macro.')
            return
        if not self._macro.get('id'):
            self._macro['id'] = 'm_' + uuid.uuid4().hex[:8]
        self._macro['label'] = name
        self._macro['shortcut'] = self.txt_shortcut.text().strip()
        self._macro['macro_code'] = self.code_edit.toPlainText()
        self._macro['_group_id'] = self.cmb_group.currentData()
        self.saved.emit(dict(self._macro))
        self.accept()
