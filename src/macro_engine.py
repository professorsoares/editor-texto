# -*- coding: utf-8 -*-
from __future__ import annotations
import time, traceback, multiprocessing as mp
from dataclasses import dataclass
from typing import Dict, Any, Optional, List, Tuple

@dataclass
class MacroResult:
    ok: bool
    output: str
    error: str
    ops: List[Tuple[str, Any]]

class ChildEditorAPI:
    def __init__(self, snapshot: Dict[str, Any], ops: List[Tuple[str, Any]]):
        self._snap = snapshot; self._ops = ops
    def get_text(self): return self._snap.get('text','')
    def get_selection(self): return self._snap.get('selection','')
    def get_cursor_pos(self): return int(self._snap.get('cursor_pos',0))
    def set_text(self, text: str): self._ops.append(('set_text', text))
    def replace_selection(self, text: str): self._ops.append(('replace_selection', text))
    def insert_text(self, text: str): self._ops.append(('insert_text', text))
    def set_cursor_pos(self, pos: int): self._ops.append(('set_cursor_pos', int(pos)))
    def clipboard_get(self): return self._snap.get('clipboard','')
    def clipboard_set(self, text: str): self._ops.append(('clipboard_set', text))

class AppFacade:
    def __init__(self, msgs: List[Tuple[str,str]]): self._msgs = msgs
    def show_info(self, msg: str): self._msgs.append(('info', msg))
    def show_error(self, msg: str): self._msgs.append(('error', msg))
    def ask_input(self, prompt: str) -> str: self._msgs.append(('ask', prompt)); return ''
    def trigger_action(self, action_name: str): self._msgs.append(('action', action_name))

# Child process

def _child_execute(code: str, snapshot: Dict[str, Any], allow_modules: List[str], conn):
    import io, contextlib
    output = io.StringIO(); ops: List[Tuple[str, Any]] = []; msgs: List[Tuple[str,str]] = []
    try:
        safe_builtins = {'abs':abs,'min':min,'max':max,'sum':sum,'len':len,'range':range,'enumerate':enumerate,'print':print}
        def _safe_import(name, *args, **kwargs):
            base = name.split('.')[0]
            if base in allow_modules: return __import__(name, *args, **kwargs)
            raise ImportError('Import não permitido: %s' % name)
        safe_builtins['__import__'] = _safe_import
        glb = {'__builtins__': safe_builtins}; loc = {}
        ed = ChildEditorAPI(snapshot, ops); app = AppFacade(msgs)
        glb.update({'editor': ed, 'app': app, 'path': snapshot.get('path')})
        with contextlib.redirect_stdout(output): exec(code, glb, loc)
        conn.send(MacroResult(True, output.getvalue(), '', ops))
    except Exception:
        conn.send(MacroResult(False, output.getvalue(), traceback.format_exc(), ops))
    finally:
        conn.close()

class MacroEngine:
    def __init__(self, timeout_sec: float = 3.0): self.timeout = timeout_sec
    def run(self, code: str, snapshot: Dict[str, Any], allow_modules: Optional[List[str]] = None) -> MacroResult:
        parent_conn, child_conn = mp.Pipe(False)
        allow = allow_modules or ['re','math','random','datetime','time']
        p = mp.Process(target=_child_execute, args=(code, snapshot, allow, child_conn))
        p.start(); start = time.time(); result: Optional[MacroResult] = None
        while time.time() - start < self.timeout:
            if parent_conn.poll(0.05): result = parent_conn.recv(); break
            time.sleep(0.01)
        if result is None:
            p.terminate(); return MacroResult(False, '', 'Tempo limite excedido ao executar a macro.', [])
        p.join(0.1)
        if p.is_alive(): p.terminate()
        return result
