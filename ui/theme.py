"""Application stylesheet."""
APP_STYLE = """
QWidget { background: #171a20; color: #e6e9ef; font-family: Segoe UI, sans-serif; font-size: 10pt; }
QMainWindow { background: #171a20; }
QMenuBar, QMenu { background: #202630; color: #e6e9ef; }
QMenuBar::item:selected, QMenu::item:selected { background: #30445e; }
QToolBar { background: #202630; border: 0; spacing: 8px; padding: 6px; }
QToolButton, QPushButton { background: #293443; border: 1px solid #3a485a; border-radius: 5px; padding: 7px 11px; }
QToolButton:hover, QPushButton:hover { background: #35465b; }
QLineEdit, QPlainTextEdit, QTreeView, QTableWidget, QTabWidget::pane { background: #101318; border: 1px solid #303946; border-radius: 4px; }
QHeaderView::section { background: #252e3a; color: #cbd5e1; padding: 6px; border: 0; }
QTabBar::tab { background: #222a35; padding: 8px 14px; margin-right: 2px; }
QTabBar::tab:selected { background: #34465c; }
QStatusBar { background: #202630; color: #aab6c5; }
QSplitter::handle { background: #303946; }
"""
