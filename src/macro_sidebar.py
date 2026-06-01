# -*- coding: utf-8 -*-
from PySide6 import QtCore, QtGui, QtWidgets


class MacroSidebar(QtWidgets.QDockWidget):
    run_macro = QtCore.Signal(dict)
    edit_macro = QtCore.Signal(dict)
    delete_macro_requested = QtCore.Signal(str)       # macro id
    new_macro_requested = QtCore.Signal(str)          # group id ('' = default)

    def __init__(self, parent=None):
        super().__init__('Macros', parent)
        self.setAllowedAreas(
            QtCore.Qt.LeftDockWidgetArea | QtCore.Qt.RightDockWidgetArea
        )
        self._build_ui()

    def _build_ui(self):
        container = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(container)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)

        header = QtWidgets.QHBoxLayout()
        lbl = QtWidgets.QLabel('<b>Macros</b>')
        btn_new = QtWidgets.QPushButton('+')
        btn_new.setFixedWidth(28)
        btn_new.setToolTip('Nova macro')
        btn_new.clicked.connect(lambda: self.new_macro_requested.emit(''))
        header.addWidget(lbl)
        header.addStretch()
        header.addWidget(btn_new)
        layout.addLayout(header)

        self.tree = QtWidgets.QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.tree.setMinimumWidth(180)
        self.tree.setIndentation(16)
        layout.addWidget(self.tree)

        self.setWidget(container)

        self.tree.itemDoubleClicked.connect(self._on_double_click)
        self.tree.customContextMenuRequested.connect(self._on_context_menu)

    def load_groups(self, groups):
        expanded = self._expanded_state()
        self.tree.clear()
        for group in groups:
            gid = group.get('id', '')
            grp_item = QtWidgets.QTreeWidgetItem([group.get('label', '?')])
            grp_item.setData(0, QtCore.Qt.UserRole, {'_type': 'group', **group})
            f = grp_item.font(0)
            f.setBold(True)
            grp_item.setFont(0, f)
            for macro in group.get('macros', []):
                label = macro.get('label', '(sem nome)')
                sc = macro.get('shortcut', '')
                display = f"{label}  [{sc}]" if sc else label
                m_item = QtWidgets.QTreeWidgetItem([display])
                m_item.setToolTip(0, macro.get('macro_code', ''))
                m_item.setData(0, QtCore.Qt.UserRole, {
                    '_type': 'macro',
                    '_group_id': gid,
                    **macro,
                })
                grp_item.addChild(m_item)
            self.tree.addTopLevelItem(grp_item)
            grp_item.setExpanded(expanded.get(gid, True))

    def _expanded_state(self):
        state = {}
        for i in range(self.tree.topLevelItemCount()):
            item = self.tree.topLevelItem(i)
            data = item.data(0, QtCore.Qt.UserRole) or {}
            state[data.get('id', str(i))] = item.isExpanded()
        return state

    def _on_double_click(self, item, _col):
        data = item.data(0, QtCore.Qt.UserRole)
        if data and data.get('_type') == 'macro':
            self.run_macro.emit(data)

    def _on_context_menu(self, pos):
        item = self.tree.itemAt(pos)
        if not item:
            return
        data = item.data(0, QtCore.Qt.UserRole) or {}
        menu = QtWidgets.QMenu(self)
        if data.get('_type') == 'macro':
            menu.addAction('Executar').triggered.connect(
                lambda: self.run_macro.emit(data)
            )
            menu.addAction('Editar...').triggered.connect(
                lambda: self.edit_macro.emit(data)
            )
            menu.addSeparator()
            mid = data.get('id', '')
            lbl = data.get('label', '')
            menu.addAction('Excluir').triggered.connect(
                lambda: self._confirm_delete(mid, lbl)
            )
        elif data.get('_type') == 'group':
            gid = data.get('id', '')
            menu.addAction('Nova macro neste grupo').triggered.connect(
                lambda: self.new_macro_requested.emit(gid)
            )
        menu.exec(self.tree.viewport().mapToGlobal(pos))

    def _confirm_delete(self, macro_id: str, label: str):
        reply = QtWidgets.QMessageBox.question(
            self, 'Excluir macro',
            f'Excluir a macro "{label}"?',
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
        )
        if reply == QtWidgets.QMessageBox.Yes:
            self.delete_macro_requested.emit(macro_id)
