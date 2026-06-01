# -*- coding: utf-8 -*-
from PySide6 import QtCore, QtGui, QtWidgets

class LineNumberArea(QtWidgets.QWidget):
    def __init__(self, editor):
        super().__init__(editor)
        self.editor = editor
    def sizeHint(self):
        return QtCore.QSize(self.editor.line_number_area_width(), 0)
    def paintEvent(self, event):
        self.editor.line_number_area_paint_event(event)

class EditorWidget(QtWidgets.QPlainTextEdit):
    cursorInfoChanged = QtCore.Signal(int, int)
    def __init__(self, parent=None, show_line_numbers=True):
        super().__init__(parent)
        self.setTabStopDistance(4 * self.fontMetrics().horizontalAdvance(' '))
        self._modified = False
        self._show_ln = show_line_numbers
        self.lineNumberArea = LineNumberArea(self)
        self.blockCountChanged.connect(self.update_line_number_area_width)
        self.updateRequest.connect(self.update_line_number_area)
        self.cursorPositionChanged.connect(self._on_cursor)
        self.document().modificationChanged.connect(self._on_modified)
        self.update_line_number_area_width(0)
    def set_show_line_numbers(self, show: bool):
        self._show_ln = show; self.update_line_number_area_width(0); self.update()
    def line_number_area_width(self):
        if not self._show_ln: return 0
        digits = 1; max_count = max(1, self.blockCount())
        while max_count >= 10: max_count //= 10; digits += 1
        return 3 + self.fontMetrics().horizontalAdvance('9') * digits
    def update_line_number_area_width(self, _):
        self.setViewportMargins(self.line_number_area_width(), 0, 0, 0)
    def update_line_number_area(self, rect, dy):
        if dy: self.lineNumberArea.scroll(0, dy)
        else: self.lineNumberArea.update(0, rect.y(), self.lineNumberArea.width(), rect.height())
        if rect.contains(self.viewport().rect()): self.update_line_number_area_width(0)
    def line_number_area_paint_event(self, event):
        if not self._show_ln: return
        p = QtGui.QPainter(self.lineNumberArea)
        # Ajuste de fundo do gutter conforme tema (claro/escuro)
        pal = self.palette(); window = pal.color(QtGui.QPalette.Window)
        if window.value() < 128: p.fillRect(event.rect(), QtGui.QColor(45,45,48))
        else: p.fillRect(event.rect(), QtGui.QColor(240,240,240))
        block = self.firstVisibleBlock(); num = block.blockNumber()
        top = self.blockBoundingGeometry(block).translated(self.contentOffset()).top()
        bottom = top + self.blockBoundingRect(block).height()
        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                p.setPen(QtGui.QColor(128,128,128))
                p.drawText(0, int(top), self.lineNumberArea.width()-4, int(self.fontMetrics().height()), QtCore.Qt.AlignRight, str(num+1))
            block = block.next(); top = bottom; bottom = top + self.blockBoundingRect(block).height(); num += 1
    def resizeEvent(self, event):
        super().resizeEvent(event)
        cr = self.contentsRect(); self.lineNumberArea.setGeometry(QtCore.QRect(cr.left(), cr.top(), self.line_number_area_width(), cr.height()))
    def _on_cursor(self):
        c = self.textCursor(); self.cursorInfoChanged.emit(c.blockNumber()+1, c.positionInBlock()+1)
    def _on_modified(self, changed: bool): self._modified = changed
    def is_modified(self) -> bool: return self.document().isModified()
    def set_modified(self, value: bool): self.document().setModified(value)
    def adapter(self): return EditorAdapter(self)

class EditorAdapter:
    def __init__(self, editor: EditorWidget): self._ed = editor
    def get_text(self) -> str: return self._ed.toPlainText()
    def set_text(self, text: str) -> None: self._ed.setPlainText(text)
    def get_selection(self) -> str:
        c = self._ed.textCursor(); return c.selectedText() or ''
    def replace_selection(self, text: str) -> None:
        c = self._ed.textCursor(); c.insertText(text)
    def insert_text(self, text: str) -> None: self._ed.insertPlainText(text)
    def get_cursor_pos(self) -> int: return self._ed.textCursor().position()
    def set_cursor_pos(self, pos: int) -> None:
        c = self._ed.textCursor(); c.setPosition(pos); self._ed.setTextCursor(c)
    def clipboard_get(self) -> str:
        cb = QtWidgets.QApplication.clipboard(); return cb.text()
    def clipboard_set(self, text: str) -> None:
        cb = QtWidgets.QApplication.clipboard(); cb.setText(text)
