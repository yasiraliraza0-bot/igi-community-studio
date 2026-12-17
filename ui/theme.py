"""Workbench theme for IGI Community Studio."""
APP_STYLE = """
* { font-family: "Segoe UI"; font-size: 9pt; }
QWidget { background: #111820; color: #d7e0e9; }
QMainWindow { background: #0d131a; }
QMenuBar, QMenu { background: #151e28; color: #d7e0e9; border: 1px solid #2a3948; }
QMenuBar::item { padding: 6px 10px; }
QMenuBar::item:selected, QMenu::item:selected { background: #263b50; }
QToolBar#MainToolbar { background: #151e28; border: 0; border-bottom: 1px solid #2a3948; spacing: 4px; padding: 5px 8px; }
QToolBar::separator { background: #344454; width: 1px; margin: 4px 7px; }
QToolButton, QPushButton {
    background: #202c38; color: #dce5ed; border: 1px solid #344454;
    border-radius: 3px; padding: 6px 10px; min-height: 18px;
}
QToolButton:hover, QPushButton:hover { background: #2a3b4c; border-color: #52718d; }
QPushButton:pressed { background: #18232d; }
QPushButton#PrimaryButton { background: #1b6597; border: 1px solid #347eae; color: #ffffff; font-weight: 600; padding: 7px 12px; }
QPushButton#PrimaryButton:hover { background: #2478ad; }
QLineEdit, QPlainTextEdit, QTreeView, QListWidget, QTableWidget {
    background: #0d141b; color: #d7e0e9; border: 1px solid #2a3948;
    border-radius: 3px; padding: 6px; selection-background-color: #294d6a;
}
QLineEdit:focus, QPlainTextEdit:focus { border-color: #4a789b; }
QTreeView { alternate-background-color: #121b24; }
QTreeView::item { padding: 4px 2px; }
QTreeView::item:selected { background: #24445e; }
QListWidget::item { padding: 7px 6px; border-bottom: 1px solid #202c37; }
QListWidget::item:selected { background: #24445e; color: #ffffff; }
QHeaderView::section { background: #1a2733; color: #b8c7d4; padding: 7px; border: 0; border-right: 1px solid #2a3948; }
QTabWidget::pane { border: 1px solid #2a3948; background: #111820; top: -1px; }
QTabBar::tab { background: #18232e; color: #9eafbd; padding: 8px 13px; margin-right: 1px; border-bottom: 2px solid transparent; }
QTabBar::tab:selected { background: #202f3d; color: #ffffff; border-bottom: 2px solid #3985b5; }
QTabBar::tab:hover { background: #243543; }
QStatusBar { background: #151e28; color: #9eafbd; border-top: 1px solid #2a3948; }
QSplitter::handle { background: #2a3948; width: 3px; }
QFrame#WorkbenchHeader { background: #18232e; border-bottom: 1px solid #2a3948; }
QFrame#ExplorerPanel, QFrame#WorkbenchPanel { background: #121b24; border: 1px solid #2a3948; }
QLabel#HeaderCaption, QLabel#PanelHeader { background: transparent; color: #91a6b8; font-size: 8pt; font-weight: 700; letter-spacing: 1px; }
QLabel#WorkspacePath { background: transparent; color: #dce5ed; }
QLabel#PageTitle { background: transparent; color: #edf2f6; font-size: 15pt; font-weight: 600; }
QLabel#MutedText { background: transparent; color: #8295a6; font-size: 8pt; }
QScrollBar:vertical { background: #111820; width: 11px; margin: 1px; }
QScrollBar::handle:vertical { background: #35495a; border-radius: 3px; min-height: 24px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QProgressBar { background: #0d141b; border: 1px solid #2a3948; border-radius: 3px; text-align: center; }
QProgressBar::chunk { background: #2879aa; }
"""