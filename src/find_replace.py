# -*- coding: utf-8 -*-
from PySide6 import QtGui, QtWidgets
class FindReplaceDialog(QtWidgets.QDialog):
    def __init__(self, parent=None, for_replace: bool = False):
        super().__init__(parent)
        self.setWindowTitle('Localizar' + (' / Substituir' if for_replace else ''))
        self.setModal(True)
        self.txt_find = QtWidgets.QLineEdit(); self.txt_replace = QtWidgets.QLineEdit()
        self.chk_case = QtWidgets.QCheckBox('Diferenciar maiúsc./minúsc.'); self.chk_regex = QtWidgets.QCheckBox('Regex')
        btn_find_next = QtWidgets.QPushButton('Localizar próximo'); btn_replace = QtWidgets.QPushButton('Substituir'); btn_replace_all = QtWidgets.QPushButton('Substituir tudo'); btn_close = QtWidgets.QPushButton('Fechar')
        layout = QtWidgets.QGridLayout(self)
        layout.addWidget(QtWidgets.QLabel('Procurar por:'), 0, 0); layout.addWidget(self.txt_find, 0, 1, 1, 3)
        if for_replace:
            layout.addWidget(QtWidgets.QLabel('Substituir por:'), 1, 0); layout.addWidget(self.txt_replace, 1, 1, 1, 3)
        layout.addWidget(self.chk_case, 2, 0); layout.addWidget(self.chk_regex, 2, 1)
        layout.addWidget(btn_find_next, 3, 0); layout.addWidget(btn_replace, 3, 1); layout.addWidget(btn_replace_all, 3, 2); layout.addWidget(btn_close, 3, 3)
        btn_close.clicked.connect(self.reject)
        self.btn_find_next = btn_find_next; self.btn_replace = btn_replace; self.btn_replace_all = btn_replace_all
