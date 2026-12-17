"""Field workstation visual system for IGI Community Studio."""
APP_STYLE = """
* { font-family: "Segoe UI"; font-size: 9pt; }
QWidget { background: #191d18; color: #d9ddcf; }
QMainWindow { background: #141812; }
QMenuBar, QMenu { background: #20261d; color: #d9ddcf; border: 1px solid #3b4433; }
QMenuBar::item { padding: 6px 10px; }
QMenuBar::item:selected, QMenu::item:selected { background: #39432f; }
QToolBar#MainToolbar { background: #20261d; border: 0; border-bottom: 1px solid #414a37; spacing: 5px; padding: 5px 8px; }
QToolBar::separator { background: #4a5440; width: 1px; margin: 4px 7px; }
QToolButton, QPushButton {
    background: #30382a; color: #e0e3d6; border: 1px solid #4a5540;
    border-radius: 2px; padding: 6px 10px; min-height: 18px;
}
QToolButton:hover, QPushButton:hover { background: #3b4731; border-color: #83916a; }
QPushButton:pressed { background: #242b20; }
QPushButton#PrimaryButton { background: #596747; border: 1px solid #87956c; color: #ffffff; font-weight: 700; padding: 7px 12px; }
QPushButton#PrimaryButton:hover { background: #687953; }
QLineEdit, QPlainTextEdit, QTreeView, QTreeWidget, QListWidget, QTableWidget {
    background: #111610; color: #d5dacb; border: 1px solid #394332;
    border-radius: 2px; padding: 5px; selection-background-color: #48583b;
}
QLineEdit:focus, QPlainTextEdit:focus { border-color: #a68b52; }
QTreeView, QTreeWidget { alternate-background-color: #1a2018; }
QTreeView::item, QTreeWidget::item { padding: 4px 2px; }
QTreeView::item:selected, QTreeWidget::item:selected { background: #46543a; color: #ffffff; }
QTreeWidget::branch { background: #171c15; }
QListWidget::item { padding: 7px 6px; border-bottom: 1px solid #293125; }
QListWidget::item:selected { background: #46543a; color: #ffffff; }
QHeaderView::section { background: #2a3224; color: #c1c9b3; padding: 7px; border: 0; border-right: 1px solid #414a37; }
QTabWidget::pane { border: 1px solid #3a4432; background: #191f17; top: -1px; }
QTabBar::tab { background: #242c20; color: #aeb69f; padding: 8px 13px; margin-right: 1px; border-bottom: 2px solid transparent; }
QTabBar::tab:selected { background: #343e2b; color: #ffffff; border-bottom: 2px solid #c09a58; }
QTabBar::tab:hover { background: #3b4730; }
QStatusBar { background: #20261d; color: #aeb69f; border-top: 1px solid #414a37; }
QDockWidget { color: #d9ddcf; font-weight: 700; }
QDockWidget::title { background: #2a3224; padding: 7px 9px; border: 1px solid #414a37; }
QSplitter::handle { background: #3c4633; width: 3px; }
QFrame#IdentityBar { background: #22291f; border-bottom: 1px solid #596447; }
QLabel#StudioMark { background: #65744e; color: #ffffff; border: 1px solid #9aa77d; font-size: 12pt; font-weight: 900; min-width: 42px; max-width: 42px; min-height: 34px; max-height: 34px; }
QLabel#StudioTitle { background: transparent; color: #e7e9dc; font-size: 11pt; font-weight: 800; letter-spacing: 1px; }
QLabel#StudioSubtitle { background: transparent; color: #a2ad8d; font-size: 7pt; font-weight: 700; letter-spacing: 1px; }
QLabel#WorkspacePath { background: transparent; color: #d3c49e; font-size: 8pt; font-weight: 700; }
QLabel#Eyebrow { background: transparent; color: #b89a61; font-size: 8pt; font-weight: 800; letter-spacing: 2px; }
QLabel#PageTitle { background: transparent; color: #e8eadf; font-size: 19pt; font-weight: 800; letter-spacing: 1px; }
QLabel#PageDescription { background: transparent; color: #a8b09b; font-size: 9pt; }
QLabel#SessionStamp { background: #252d20; color: #c3cbaF; border: 1px solid #4b5840; padding: 6px 9px; font-size: 8pt; font-weight: 700; }
QLabel#PanelHeader { background: transparent; color: #c0a36b; font-size: 8pt; font-weight: 800; letter-spacing: 1px; }
QFrame#ReadoutStrip { background: #22291f; border: 1px solid #46513a; }
QFrame#ReadoutCell { background: transparent; border-right: 1px solid #46513a; }
QLabel#ReadoutLabel { background: transparent; color: #9da88a; font-size: 7pt; font-weight: 800; letter-spacing: 1px; }
QLabel#ReadoutValue { background: transparent; color: #e5e6d9; font-size: 12pt; font-weight: 700; }
QFrame#WorkPanel { background: #1c231a; border: 1px solid #3c4733; }
QFrame#BoundaryRow { background: #222a1f; border-left: 3px solid #8b7951; }
QLabel#BoundaryCode { background: transparent; color: #c09a58; font-size: 8pt; font-weight: 800; }
QLabel#BoundaryTitle { background: transparent; color: #dfe2d5; font-size: 8pt; font-weight: 800; letter-spacing: 1px; }
QLabel#BoundaryDetail { background: transparent; color: #9fa995; font-size: 8pt; }
QLabel#FooterStamp { background: transparent; color: #75816a; font-size: 7pt; font-weight: 700; letter-spacing: 1px; }
QScrollBar:vertical { background: #171c15; width: 11px; margin: 1px; }
QScrollBar::handle:vertical { background: #4b5840; border-radius: 2px; min-height: 24px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QProgressBar { background: #111610; border: 1px solid #394332; border-radius: 2px; text-align: center; }
QProgressBar::chunk { background: #87956c; }
"""