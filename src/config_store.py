# -*- coding: utf-8 -*-
from __future__ import annotations
import json, os
from typing import Any, Dict

DEFAULT_CONFIG: Dict[str, Any] = {
    "version": 3,
    "ui": {"toolbar_style": "text_below", "theme": "light"},
    "toolbars": [
        {"area": "top", "buttons": []},
        {"area": "left", "buttons": []},
        {"area": "right", "buttons": []},
        {"area": "bottom", "buttons": []},
    ],
    "editor": {"word_wrap": True, "font_family": "Consolas", "font_size": 12, "show_line_numbers": True},
}

class ConfigStore:
    def __init__(self, path: str):
        self.path = path
        self.data: Dict[str, Any] = {}
    def load(self) -> None:
        if not os.path.exists(self.path):
            self.data = DEFAULT_CONFIG.copy(); self.save(); return
        with open(self.path, 'r', encoding='utf-8') as f:
            try: self.data = json.load(f)
            except Exception: self.data = DEFAULT_CONFIG.copy()
        self._validate()
    def save(self) -> None:
        with open(self.path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
    def _validate(self) -> None:
        if not isinstance(self.data, dict): self.data = DEFAULT_CONFIG.copy()
        self.data.setdefault('version', 3)
        self.data.setdefault('ui', {}).setdefault('toolbar_style', 'text_below')
        self.data.setdefault('ui', {}).setdefault('theme', 'light')
        ed = self.data.setdefault('editor', {})
        ed.setdefault('word_wrap', True); ed.setdefault('font_family','Consolas'); ed.setdefault('font_size',12); ed.setdefault('show_line_numbers', True)
        toolbars = self.data.get('toolbars'); toolbars = toolbars if isinstance(toolbars, list) else []
        area_map = {tb.get('area','top'): tb for tb in toolbars if isinstance(tb, dict)}
        self.data['toolbars'] = [{"area": a, "buttons": area_map.get(a, {}).get('buttons', [])} for a in ['top','left','right','bottom']]
        self.data.setdefault('macro_groups', [])
    def get_toolbars(self): return self.data.get('toolbars', [])
    def get_editor(self): return self.data.get('editor', {})
    def get_macro_groups(self): return self.data.get('macro_groups', [])
    def save_macro(self, macro: Dict[str, Any]) -> None:
        group_id = macro.get('_group_id', '')
        groups = self.data.setdefault('macro_groups', [])
        for g in groups:
            g['macros'] = [m for m in g.get('macros', []) if m.get('id') != macro.get('id')]
        target = next((g for g in groups if g.get('id') == group_id), None)
        if target is None:
            target = {'id': group_id or 'grp_geral', 'label': 'Geral', 'macros': []}
            groups.append(target)
        clean = {k: v for k, v in macro.items() if not k.startswith('_')}
        target.setdefault('macros', []).append(clean)
        self.save()
    def delete_macro(self, macro_id: str) -> None:
        for g in self.data.get('macro_groups', []):
            g['macros'] = [m for m in g.get('macros', []) if m.get('id') != macro_id]
        self.save()
