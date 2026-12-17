"""Read-only viewer for readable IGI QSC source files."""
import hashlib
from pathlib import Path

from PySide6.QtCore import Qt, QRect
from PySide6.QtGui import QColor, QPainter, QTextCharFormat, QSyntaxHighlighter
from PySide6.QtCore import QRegularExpression
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QPlainTextEdit, QMessageBox, QWidget
)

MAX_SOURCE_BYTES = 2 * 1024 * 1024


def read_qsc_source(path):
    source_path = Path(path)
    size = source_path.stat().st_size
    if size > MAX_SOURCE_BYTES:
        raise ValueError(f"Source file is {size:,} bytes; the viewer limit is {MAX_SOURCE_BYTES:,} bytes.")
    raw = source_path.read_bytes()
    try:
        content = raw.decode("utf-8-sig")
        encoding = "UTF-8"
    except UnicodeDecodeError:
        content = raw.decode("cp1252")
        encoding = "Windows-1252"
    return {
        "content": content,
        "encoding": encoding,
        "size": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


class LineNumberArea(QWidget):
    def __init__(self, editor):
        super().__init__(editor)
        self.editor = editor

    def sizeHint(self):
        return self.editor.line_number_area_size()

    def paintEvent(self, event):
        self.editor.paint_line_number_area(event)


class LineNumberEditor(QPlainTextEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.line_number_area = LineNumberArea(self)
        self.blockCountChanged.connect(self.update_line_number_width)
        self.updateRequest.connect(self.update_line_number_area)
        self.cursorPositionChanged.connect(self.update_line_number_area)
        self.update_line_number_width(0)

    def line_number_area_size(self):
        digits = max(2, len(str(max(1, self.blockCount()))))
        return self.fontMetrics().horizontalAdvance("9" * digits) + 12

    def update_line_number_width(self, _):
        self.setViewportMargins(self.line_number_area_size(), 0, 0, 0)

    def update_line_number_area(self, rect, dy):
        if dy:
            self.line_number_area.scroll(0, dy)
        else:
            self.line_number_area.update(0, rect.y(), self.line_number_area.width(), rect.height())
        if rect.contains(self.viewport().rect()):
            self.update_line_number_width(0)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        contents = self.contentsRect()
        self.line_number_area.setGeometry(
            QRect(contents.left(), contents.top(), self.line_number_area_size(), contents.height())
        )

    def paint_line_number_area(self, event):
        painter = QPainter(self.line_number_area)
        painter.fillRect(event.rect(), QColor("#202720"))
        block = self.firstVisibleBlock()
        block_number = block.blockNumber()
        top = int(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        bottom = top + int(self.blockBoundingRect(block).height())
        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                painter.setPen(QColor("#829078"))
                painter.drawText(
                    0, top, self.line_number_area.width() - 6, self.fontMetrics().height(),
                    Qt.AlignmentFlag.AlignRight, str(block_number + 1)
                )
            block = block.next()
            block_number += 1
            top = bottom
            bottom = top + int(self.blockBoundingRect(block).height())


class QscHighlighter(QSyntaxHighlighter):
    """Lightweight visual highlighting; this is not a QSC parser."""

    def __init__(self, document):
        super().__init__(document)
        self.rules = []
        comment = QTextCharFormat()
        comment.setForeground(QColor("#829078"))
        self.rules.append((QRegularExpression(r"//[^\n]*"), comment))
        string = QTextCharFormat()
        string.setForeground(QColor("#c9a86a"))
        self.rules.append((QRegularExpression(r'"(?:\\.|[^"\\])*"'), string))
        keyword = QTextCharFormat()
        keyword.setForeground(QColor("#9fb58b"))
        keyword.setFontWeight(700)
        self.rules.append((QRegularExpression(r"\b(?:TRUE|FALSE|NULL|TASKTYPE_[A-Z0-9_]+)\b"), keyword))
        function = QTextCharFormat()
        function.setForeground(QColor("#8fb7c4"))
        self.rules.append((QRegularExpression(r"\b[A-Za-z_][A-Za-z0-9_]*(?=\s*\()"), function))

    def highlightBlock(self, text):
        for expression, fmt in self.rules:
            match = expression.globalMatch(text)
            while match.hasNext():
                item = match.next()
                self.setFormat(item.capturedStart(), item.capturedLength(), fmt)


class QscSourceViewerDialog(QDialog):
    def __init__(self, path, parent=None):
        super().__init__(parent)
        self.path = Path(path)
        self.setWindowTitle("IGI Community Studio — QSC Source Viewer")
        self.resize(1080, 760)
        self._build_ui()
        self._load_source()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        header = QHBoxLayout()
        title = QLabel("QSC SOURCE INSPECTOR")
        title.setObjectName("PageTitle")
        header.addWidget(title)
        header.addStretch(1)
        self.status = QLabel("Loading source…")
        header.addWidget(self.status)
        layout.addLayout(header)

        self.path_label = QLabel(str(self.path))
        self.path_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.path_label.setWordWrap(True)
        layout.addWidget(self.path_label)

        search_row = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Find text in this source file…")
        self.search.returnPressed.connect(self.find_next)
        search_row.addWidget(self.search, 1)
        find_button = QPushButton("FIND NEXT")
        find_button.clicked.connect(self.find_next)
        search_row.addWidget(find_button)
        layout.addLayout(search_row)

        self.editor = LineNumberEditor()
        self.editor.setReadOnly(True)
        self.editor.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.editor.setPlaceholderText("Readable QSC source will appear here.")
        self.editor.setStyleSheet(
            "QPlainTextEdit { background: #171b18; color: #d2d5cb; "
            "selection-background-color: #53634a; font-family: Consolas; font-size: 10pt; }"
        )
        self.highlighter = QscHighlighter(self.editor.document())
        layout.addWidget(self.editor, 1)

        self.metadata = QLabel("")
        self.metadata.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.metadata.setWordWrap(True)
        layout.addWidget(self.metadata)

        footer = QLabel(
            "Read-only text inspection. Highlighting is visual only; no syntax validation, decompilation, "
            "compilation, or changes to the original file are performed."
        )
        footer.setWordWrap(True)
        layout.addWidget(footer)

        close_row = QHBoxLayout()
        close_row.addStretch(1)
        close_button = QPushButton("CLOSE")
        close_button.clicked.connect(self.accept)
        close_row.addWidget(close_button)
        layout.addLayout(close_row)

    def _load_source(self):
        try:
            info = read_qsc_source(self.path)
        except (OSError, UnicodeError, ValueError) as exc:
            QMessageBox.warning(self, "Could not open QSC source", str(exc))
            self.reject()
            return
        self.editor.setPlainText(info["content"])
        line_count = max(1, info["content"].count("\n") + 1)
        self.status.setText(f"{line_count:,} lines")
        self.metadata.setText(
            f"Encoding: {info['encoding']}   •   Size: {info['size']:,} bytes   •   "
            f"SHA-256: {info['sha256']}"
        )

    def find_next(self):
        query = self.search.text()
        if not query:
            return
        if not self.editor.find(query):
            cursor = self.editor.textCursor()
            cursor.movePosition(cursor.MoveOperation.Start)
            self.editor.setTextCursor(cursor)
            if not self.editor.find(query):
                self.status.setText("No match")
                return
        self.status.setText("Match found")
