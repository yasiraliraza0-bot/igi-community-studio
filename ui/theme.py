"""Olive-charcoal tactical desktop UI styling for IGI Community Studio."""
APP_STYLE = """
* { font-family: "Tahoma"; font-size: 9pt; }
QWidget { background: #1e221b; color: #d7ddce; }
QMainWindow { background: #1a1e18; }
QMenuBar, QMenu { background: #282e24; color: #d7ddce; border: 1px solid #4c5844; }
QMenuBar::item { padding: 4px 8px; }
QMenuBar::item:selected, QMenu::item:selected { background: #4c5844; }
QToolBar#MainToolbar { background: #282e24; border: 0; border-bottom: 1px solid #4c5844; spacing: 3px; padding: 3px 5px; }
QToolBar::separator { background: #4c5844; width: 1px; margin: 3px 5px; }
QToolButton, QPushButton {
    background: #343c2e; color: #e0e5d7; border: 1px solid #141811;
    border-top-color: #68765a; border-left-color: #68765a;
    border-right-color: #11150f; border-bottom-color: #11150f;
    border-radius: 2px; padding: 4px 8px; min-height: 18px;
}
QToolButton:hover, QPushButton:hover { background: #414b36; border-top-color: #879578; border-left-color: #879578; }
QToolButton:pressed, QPushButton:pressed { background: #252b21; border-top-color: #11150f; border-left-color: #11150f; border-right-color: #68765a; border-bottom-color: #68765a; }
QPushButton#PrimaryButton { background: #4c5844; color: #ffffff; font-weight: 700; }
QLineEdit, QPlainTextEdit, QTreeView, QTreeWidget, QListWidget, QTableWidget {
    background: #171b15; color: #d7ddce; border: 1px solid #4c5844;
    border-radius: 2px; padding: 4px; selection-background-color: #4c5844;
}
QLineEdit:focus, QPlainTextEdit:focus { border-color: #a3b18a; }
QTreeView::item, QTreeWidget::item { padding: 3px 2px; }
QTreeView::item:selected, QTreeWidget::item:selected { background: #4c5844; color: #ffffff; }
QTreeWidget::branch { background: #1e221b; }
QTreeWidget::branch:has-siblings:!adjoins-item { border-image: none; }
QTreeWidget::branch:has-siblings:adjoins-item { border-image: none; }
QTreeWidget::branch:closed:has-children { image: none; }
QTreeWidget::branch:open:has-children { image: none; }
QListWidget::item { padding: 5px 5px; border-bottom: 1px solid #2e3529; }
QListWidget::item:selected { background: #4c5844; color: #ffffff; }
QHeaderView::section { background: #282e24; color: #c4ceb7; padding: 5px; border: 0; border-right: 1px solid #4c5844; }
QTabWidget::pane { border: 1px solid #4c5844; background: #1e221b; top: -1px; }
QTabBar::tab { background: #282e24; color: #b6c0a9; padding: 6px 10px; margin-right: 1px; border-bottom: 2px solid transparent; }
QTabBar::tab:selected { background: #343c2e; color: #ffffff; border-bottom: 2px solid #a3b18a; }
QTabBar::tab:hover { background: #414b36; }
QStatusBar#TacticalStatusBar { background: #282e24; color: #b8c2aa; border-top: 1px solid #4c5844; min-height: 22px; }
QStatusBar::item { border: 0; }
QDockWidget { color: #d7ddce; font-weight: 700; }
QDockWidget::title { background: #282e24; padding: 4px 7px; border: 0; border-bottom: 1px solid #4c5844; }
QSplitter::handle { background: #4c5844; width: 3px; }
QFrame#IdentityBar { background: #282e24; border-bottom: 1px solid #4c5844; }
QLabel#StudioTitle { background: transparent; color: #e1e6d8; font-size: 12pt; font-weight: 800; letter-spacing: 1px; }
QLabel#WorkspacePath { background: transparent; color: #a3b18a; font-size: 8pt; font-weight: 700; }
QLabel#Eyebrow { background: transparent; color: #a3b18a; font-size: 8pt; font-weight: 700; }
QLabel#PageTitle { background: transparent; color: #e1e6d8; font-size: 14pt; font-weight: 700; letter-spacing: 1px; }
QLabel#SessionStamp { background: #282e24; color: #c6d0b8; border: 1px solid #4c5844; padding: 4px 7px; font-size: 8pt; font-weight: 700; }
QLabel#PanelHeader { background: transparent; color: #a3b18a; font-size: 8pt; font-weight: 800; letter-spacing: 1px; }
QFrame#WorkspaceLine { background: #282e24; border: 1px solid #4c5844; }
QLabel#MonoReadout, QLabel#StatusMono { background: transparent; color: #c6d0b8; font-size: 8pt; }
QFrame#WorkPanel { background: #22271f; border: 1px solid #4c5844; }
QLabel#BoundaryDetail { background: transparent; color: #aeb8a1; font-size: 8pt; }
QPushButton#QuickAction { text-align: left; }
QFrame#StatusLed { background: #a3b18a; border: 1px solid #d2dcc2; }
QLabel#StatusIndicator { background: transparent; color: #a3b18a; font-size: 8pt; font-weight: 800; padding: 0 7px 0 2px; }
QScrollBar:vertical { background: #1e221b; width: 10px; margin: 1px; }
QScrollBar::handle:vertical { background: #4c5844; border: 1px solid #68765a; min-height: 22px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QProgressBar { background: #171b15; border: 1px solid #4c5844; text-align: center; }
QProgressBar::chunk { background: #a3b18a; }
"""