# -*- coding: utf-8 -*-
from typing import List, Dict, Any
import json
from PySide6 import QtWidgets

AREAS = ['top','left','right','bottom']
TEMPLATES = {
    'Ordenar linhas (A→Z)': (
        'lines = editor.get_text().splitlines()\n'
        'lines.sort()\n'
        'editor.set_text("\\n".join(lines))'
    ),
    'Remover duplicadas': (
        'lines = editor.get_text().splitlines()\n'
        'seen = set()\n'
        'out = []\n'
        'for l in lines:\n'
        '    if l not in seen:\n'
        '        seen.add(l)\n'
        '        out.append(l)\n'
        'editor.set_text("\\n".join(out))'
    ),
    'Adicionar prefixo': (
        "p = app.ask_input('Prefixo:')\n"
        "if p is None: p = ''\n"
        'lines = editor.get_text().splitlines()\n'
        'editor.set_text("\\n".join([p + l for l in lines]))'
    ),
    'Alternar comentário': (
        "sel = editor.get_selection()\n"
        "text = editor.get_text()\n"
        "if sel:\n"
        "    lines = sel.split('\\n')\n"
        "    def toggle(line):\n"
        "        s = line.lstrip()\n"
        "        prefix = line[:len(line)-len(s)]\n"
        "        return prefix + (s[1:] if s.startswith('#') else '#' + s)\n"
        "    editor.replace_selection('\\n'.join(toggle(l) for l in lines))\n"
        "else:\n"
        "    pos = editor.get_cursor_pos()\n"
        "    start = text.rfind('\\n', 0, pos) + 1\n"
        "    end = text.find('\\n', pos)\n"
        "    end = len(text) if end == -1 else end\n"
        "    line = text[start:end]\n"
        "    s = line.lstrip()\n"
        "    prefix = line[:len(line)-len(s)]\n"
        "    new_line = prefix + (s[1:] if s.startswith('#') else '#' + s)\n"
        "    editor.set_text(text[:start] + new_line + text[end:])"
    ),
}

class SettingsDialog(QtWidgets.QDialog):
    def __init__(self, parent, store):
        super().__init__(parent)
        self.setWindowTitle('Configurações')
        self.resize(900, 560)
        self.store = store; self.data = store.data
        self.tabs = QtWidgets.QTabWidget()
        self.tab_buttons = QtWidgets.QWidget(); self.tab_macros = QtWidgets.QWidget(); self.tab_ui = QtWidgets.QWidget()
        self.tabs.addTab(self.tab_buttons, 'Botões & Atalhos'); self.tabs.addTab(self.tab_macros, 'Macros'); self.tabs.addTab(self.tab_ui, 'Tema & Toolbar')
        # Botões & Atalhos
        self.list_buttons = QtWidgets.QListWidget(); self.txt_label = QtWidgets.QLineEdit(); self.txt_icon = QtWidgets.QLineEdit(); self.btn_browse_icon = QtWidgets.QPushButton('...')
        self.txt_shortcut = QtWidgets.QLineEdit(); self.cmb_area = QtWidgets.QComboBox(); self.cmb_area.addItems(AREAS)
        self.chk_allow_os = QtWidgets.QCheckBox('Permitir módulo os nesta macro (avançado)')
        form = QtWidgets.QFormLayout(); row_icon = QtWidgets.QHBoxLayout(); row_icon.addWidget(self.txt_icon); row_icon.addWidget(self.btn_browse_icon)
        form.addRow('Rótulo:', self.txt_label); form.addRow('Ícone:', row_icon); form.addRow('Atalho:', self.txt_shortcut); form.addRow('Área:', self.cmb_area); form.addRow('', self.chk_allow_os)
        btn_add = QtWidgets.QPushButton('Adicionar botão'); btn_remove = QtWidgets.QPushButton('Remover botão')
        layout_tb = QtWidgets.QGridLayout(self.tab_buttons); layout_tb.addWidget(QtWidgets.QLabel('Botões:'), 0, 0)
        layout_tb.addWidget(self.list_buttons, 1, 0, 1, 2); layout_tb.addWidget(btn_add, 2, 0); layout_tb.addWidget(btn_remove, 2, 1); layout_tb.addLayout(form, 3, 0, 1, 2)
        # Macros
        self.txt_macro_code = QtWidgets.QPlainTextEdit(); self.btn_test_macro = QtWidgets.QPushButton('Testar macro (executa no editor)')
        self.cmb_templates = QtWidgets.QComboBox(); self.cmb_templates.addItems(list(TEMPLATES.keys())); self.btn_insert_template = QtWidgets.QPushButton('Inserir template')
        layout_mac = QtWidgets.QVBoxLayout(self.tab_macros); layout_mac.addWidget(QtWidgets.QLabel('Código Python da macro do botão selecionado:'))
        row_t = QtWidgets.QHBoxLayout(); row_t.addWidget(self.cmb_templates); row_t.addWidget(self.btn_insert_template)
        layout_mac.addLayout(row_t); layout_mac.addWidget(self.txt_macro_code, 1); layout_mac.addWidget(self.btn_test_macro)
        # UI
        self.cmb_toolbar_style = QtWidgets.QComboBox(); self.cmb_toolbar_style.addItem('Texto abaixo do ícone (padrão)', 'text_below'); self.cmb_toolbar_style.addItem('Apenas ícone (tooltip com rótulo)', 'icon_only')
        cur_style = self.store.data.get('ui', {}).get('toolbar_style', 'text_below'); self.cmb_toolbar_style.setCurrentIndex(0 if cur_style=='text_below' else 1)
        self.cmb_theme = QtWidgets.QComboBox(); self.cmb_theme.addItem('Claro', 'light'); self.cmb_theme.addItem('Escuro', 'dark')
        cur_theme = self.store.data.get('ui', {}).get('theme', 'light'); self.cmb_theme.setCurrentIndex(0 if cur_theme=='light' else 1)
        self.chk_line_numbers = QtWidgets.QCheckBox('Exibir numeração de linhas (gutter)'); self.chk_line_numbers.setChecked(bool(self.store.data.get('editor', {}).get('show_line_numbers', True)))
        ui_form = QtWidgets.QFormLayout(self.tab_ui); ui_form.addRow('Estilo da toolbar:', self.cmb_toolbar_style); ui_form.addRow('Tema:', self.cmb_theme); ui_form.addRow('', self.chk_line_numbers)
        # Rodapé
        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        btn_import = QtWidgets.QPushButton('Importar config'); btn_export = QtWidgets.QPushButton('Exportar config')
        btns.addButton(btn_import, QtWidgets.QDialogButtonBox.ActionRole); btns.addButton(btn_export, QtWidgets.QDialogButtonBox.ActionRole)
        root = QtWidgets.QVBoxLayout(self); root.addWidget(self.tabs, 1); root.addWidget(btns)
        # Eventos
        self.list_buttons.currentRowChanged.connect(self._load_selected_button)
        self.txt_label.textEdited.connect(self._apply_edit); self.txt_icon.textEdited.connect(self._apply_edit)
        self.txt_shortcut.textEdited.connect(self._apply_edit); self.cmb_area.currentTextChanged.connect(self._apply_edit)
        self.chk_allow_os.toggled.connect(self._apply_edit); self.btn_browse_icon.clicked.connect(self._browse_icon)
        self.txt_macro_code.textChanged.connect(self._apply_macro); self.btn_insert_template.clicked.connect(self._insert_template)
        btn_add.clicked.connect(self._add_button); btn_remove.clicked.connect(self._remove_button)
        btns.accepted.connect(self._accept); btns.rejected.connect(self.reject); btn_import.clicked.connect(self._import_cfg); btn_export.clicked.connect(self._export_cfg)
        self._populate()
    def _flatten_buttons(self) -> List[Dict[str,Any]]:
        items = []
        for tb in self.data.get('toolbars', []):
            for b in tb.get('buttons', []):
                bb = b.copy(); bb['area'] = tb.get('area', 'top'); items.append(bb)
        return items
    def _populate(self):
        self.buttons = self._flatten_buttons(); self.list_buttons.clear()
        for b in self.buttons:
            self.list_buttons.addItem(f"{b.get('label','(sem rótulo)')} [{b.get('shortcut','')}] - {b.get('area','top')}")
        if self.buttons: self.list_buttons.setCurrentRow(0)
    def _current(self):
        idx = self.list_buttons.currentRow();
        if 0 <= idx < len(self.buttons): return self.buttons[idx]
        return None
    def _load_selected_button(self, idx: int):
        b = self._current()
        if not b:
            self.txt_label.setText(''); self.txt_icon.setText(''); self.txt_shortcut.setText(''); self.cmb_area.setCurrentText('top'); self.txt_macro_code.setPlainText(''); self.chk_allow_os.setChecked(False); return
        self.txt_label.setText(b.get('label','')); self.txt_icon.setText(b.get('icon','')); self.txt_shortcut.setText(b.get('shortcut',''))
        self.cmb_area.setCurrentText(b.get('area','top')); self.chk_allow_os.setChecked(bool(b.get('allow_os', False)))
        self.txt_macro_code.setPlainText(b.get('macro_code',''))
    def _apply_edit(self):
        b = self._current();
        if not b: return
        b['label'] = self.txt_label.text(); b['icon'] = self.txt_icon.text(); b['shortcut'] = self.txt_shortcut.text(); b['area'] = self.cmb_area.currentText(); b['allow_os'] = bool(self.chk_allow_os.isChecked())
        self._refresh_list_titles()
    def _apply_macro(self):
        b = self._current();
        if not b: return
        b['macro_code'] = self.txt_macro_code.toPlainText()
    def _browse_icon(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, 'Escolher ícone', '', 'Imagens (*.png *.ico)')
        if path: self.txt_icon.setText(path); self._apply_edit()
    def _refresh_list_titles(self):
        for i, b in enumerate(self.buttons): self.list_buttons.item(i).setText(f"{b.get('label','(sem rótulo)')} [{b.get('shortcut','')}] - {b.get('area','top')}")
    def _add_button(self):
        newb = {"id": f"btn_custom_{len(self.buttons)+1}", "label": "Novo botão", "icon": "assets/icons/macro.png", "shortcut": "", "area": "top", "macro_code": "print('Hello')", "allow_os": False}
        self.buttons.append(newb); self.list_buttons.addItem(f"{newb['label']} [{newb['shortcut']}] - {newb['area']}"); self.list_buttons.setCurrentRow(len(self.buttons)-1)
    def _remove_button(self):
        idx = self.list_buttons.currentRow();
        if 0 <= idx < len(self.buttons): self.buttons.pop(idx); self.list_buttons.takeItem(idx); self.list_buttons.setCurrentRow(min(idx, len(self.buttons)-1)) if self.buttons else None
    def _insert_template(self):
        tpl = self.cmb_templates.currentText(); code = TEMPLATES.get(tpl, '')
        if code: self.txt_macro_code.insertPlainText(('\n' if self.txt_macro_code.toPlainText() else '') + code)
    def _validate_shortcuts(self) -> bool:
        used = {}
        for b in self.buttons:
            sc = b.get('shortcut','').strip()
            if sc:
                if sc in used:
                    QtWidgets.QMessageBox.warning(self, 'Conflito de atalho', f'Atalho "{sc}" duplicado entre "{used[sc]}" e "{b.get("label","(sem rótulo)")}".'); return False
                used[sc] = b.get('label','(sem rótulo)')
        return True
    def _accept(self):
        if not self._validate_shortcuts(): return
        by_area = {a: [] for a in AREAS}
        for b in self.buttons:
            by_area[b.get('area','top')].append({'id': b.get('id',''), 'label': b.get('label',''), 'icon': b.get('icon',''), 'shortcut': b.get('shortcut',''), 'macro_code': b.get('macro_code',''), 'allow_os': bool(b.get('allow_os', False))})
        self.store.data['toolbars'] = [{"area": a, "buttons": by_area[a]} for a in AREAS]
        style_val = self.cmb_toolbar_style.currentData() or 'text_below'; theme_val = self.cmb_theme.currentData() or 'light'
        self.store.data.setdefault('ui', {})['toolbar_style'] = style_val; self.store.data.setdefault('ui', {})['theme'] = theme_val
        self.store.data.setdefault('editor', {})['show_line_numbers'] = bool(self.chk_line_numbers.isChecked())
        self.store.save(); self.accept()
    def _import_cfg(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, 'Importar config', '', 'JSON (*.json)')
        if not path: return
        try:
            with open(path, 'r', encoding='utf-8') as f: self.store.data = json.load(f)
            self.store.save(); QtWidgets.QMessageBox.information(self, 'OK', 'Configuração importada.'); self.data = self.store.data; self._populate()
        except Exception as ex:
            QtWidgets.QMessageBox.critical(self, 'Erro', f'Falha ao importar: {ex}')
    def _export_cfg(self):
        path, _ = QtWidgets.QFileDialog.getSaveFileName(self, 'Exportar config', '', 'JSON (*.json)')
        if not path: return
        try:
            with open(path, 'w', encoding='utf-8') as f: json.dump(self.store.data, f, ensure_ascii=False, indent=2)
            QtWidgets.QMessageBox.information(self, 'OK', 'Configuração exportada.')
        except Exception as ex:
            QtWidgets.QMessageBox.critical(self, 'Erro', f'Falha ao exportar: {ex}')
