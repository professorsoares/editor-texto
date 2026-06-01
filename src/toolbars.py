# -*- coding: utf-8 -*-
from PySide6 import QtCore, QtGui, QtWidgets
from .resources import icon

class ToolbarsBuilder:
    def __init__(self, main_window): self.win = main_window; self.toolbars = []
    def clear(self):
        for tb in self.toolbars: self.win.removeToolBar(tb)
        self.toolbars.clear()
    def build(self, cfg):
        self.clear()
        ui_cfg = cfg.get('ui', {}); style = ui_cfg.get('toolbar_style', 'text_below')
        area_map = {'top': QtCore.Qt.TopToolBarArea, 'left': QtCore.Qt.LeftToolBarArea, 'right': QtCore.Qt.RightToolBarArea, 'bottom': QtCore.Qt.BottomToolBarArea}
        area_label = {'top': 'Barra superior', 'left': 'Barra lateral esquerda', 'right': 'Barra lateral direita', 'bottom': 'Barra inferior'}
        area_count = {}
        for tb_cfg in cfg.get('toolbars', []):
            area_key = tb_cfg.get('area', 'top')
            area_count[area_key] = area_count.get(area_key, 0) + 1
            base = area_label.get(area_key, 'Barra')
            count = area_count[area_key]
            name = base if count == 1 else f'{base} {count}'
            area = area_map.get(area_key, QtCore.Qt.TopToolBarArea)
            tb = QtWidgets.QToolBar(name); tb.setIconSize(QtCore.QSize(24,24))
            tb.setToolButtonStyle(QtCore.Qt.ToolButtonIconOnly if style=='icon_only' else QtCore.Qt.ToolButtonTextUnderIcon)
            for btn in tb_cfg.get('buttons', []):
                label = btn.get('label',''); macro = btn.get('macro_code','') or ''
                macro_only_action = macro.strip().startswith('app.trigger_action(')
                act = QtGui.QAction(icon(btn.get('icon','')), label if style!='icon_only' else '', self.win)
                if style == 'icon_only': act.setToolTip(label)
                sc = btn.get('shortcut','');
                if sc and not macro_only_action: act.setShortcut(QtGui.QKeySequence(sc))
                act.triggered.connect(lambda checked=False, b=btn: self.win.run_button_macro(b))
                tb.addAction(act)
            self.win.addToolBar(area, tb); self.toolbars.append(tb)
