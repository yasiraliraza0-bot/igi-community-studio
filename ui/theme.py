"""Dark, high-contrast theme for IGI Community Studio."""
APP_STYLE = """
* { font-family: "Segoe UI", sans-serif; font-size: 10pt; }
QWidget { background: #10151d; color: #e7edf5; }
QMainWindow { background: #0c1118; }
QMenuBar, QMenu { background: #151d28; color: #e7edf5; border: 1px solid #263446; }
QMenuBar::item { padding: 7px 11px; }
QMenuBar::item:selected, QMenu::item:selected { background: #263b55; }
QToolBar { background: #141d29; border: 0; border-bottom: 1px solid #263446; spacing: 7px; padding: 8px; }
QToolButton, QPushButton {
    background: #202d3d; color: #eaf2fc; border: 1px solid #34485f;
    border-radius: 7px; padding: 8px 12px; min-height: 18px;
}
QToolButton:hover, QPushButton:hover { background: #2b4059; border-color: #52749b; }
QPushButton:pressed { background: #182638; }
QPushButton#PrimaryButton { background: #1769aa; border: 1px solid #2788d2; color: white; font-weight: 700; padding: 10px 16px; }
QPushButton#PrimaryButton:hover { background: #2180c8; }
QLineEdit, QPlainTextEdit, QTreeView, QListWidget, QTableWidget {
    background: #0c121a; color: #dce6f2; border: 1px solid #29394c;
    border-radius: 7px; padding: 7px; selection-background-color: #28547c;
}
QTreeView { alternate-background-color: #121b26; }
QTreeView::item { padding: 5px 3px; }
QTreeView::item:selected { background: #21466a; }
QHeaderView::section { background: #1b2939; color: #b9c9dc; padding: 8px; border: 0; border-right: 1px solid #2a3a4d; }
QTabWidget::pane { border: 1px solid #29394c; border-radius: 8px; background: #111923; top: -1px; }
QTabBar::tab { background: #182331; color: #9fb0c4; padding: 10px 15px; margin-right: 4px; border-top-left-radius: 6px; border-top-right-radius: 6px; }
QTabBar::tab:selected { background: #263b52; color: #ffffff; }
QTabBar::tab:hover { background: #223247; }
QStatusBar { background: #141d29; color: #9eafc3; border-top: 1px solid #263446; }
QSplitter::handle { background: #263446; width: 3px; }
QFrame#Panel { background: #111923; border: 1px solid #263649; border-radius: 10px; }
QLabel#BrandTitle { background: transparent; color: #f3f7fc; font-size: 19pt; font-weight: 800; letter-spacing: 1px; }
QLabel#BrandSubtitle { background: transparent; color: #7993ad; font-size: 8pt; font-weight: 700; letter-spacing: 2px; }
QLabel#WorkspacePill { background: #182a3d; color: #9fcaf0; border: 1px solid #2b4d6c; border-radius: 12px; padding: 8px 13px; }
QLabel#SectionTitle { background: transparent; color: #9db5ce; font-size: 9pt; font-weight: 800; letter-spacing: 1px; }
QFrame#HeroPanel { background: #14283b; border: 1px solid #245075; border-radius: 10px; }
QLabel#HeroTitle { background: transparent; color: #f4f8fc; font-size: 19pt; font-weight: 750; }
QLabel#HeroDescription { background: transparent; color: #a9bfd4; font-size: 10pt; }
QFrame#MetricCard { background: #172332; border: 1px solid #2a3c50; border-radius: 9px; }
QLabel#MetricCaption { background: transparent; color: #8098b1; font-size: 8pt; font-weight: 800; letter-spacing: 1px; }
QLabel#MetricValue { background: transparent; color: #f2f7fc; font-size: 17pt; font-weight: 750; }
QLabel#MetricNote { background: transparent; color: #8498ad; font-size: 8pt; }
QFrame#ToolTile { background: #151f2c; border: 1px solid #2a3a4d; border-radius: 9px; }
QFrame#ToolTile:hover { border-color: #3e6b91; }
QLabel#TileNumber { background: transparent; color: #398dc8; font-size: 9pt; font-weight: 800; }
QLabel#TileTitle { background: transparent; color: #e8f0f8; font-size: 11pt; font-weight: 700; }
QLabel#TileDescription, QLabel#MutedText { background: transparent; color: #8fa2b8; font-size: 9pt; }
QScrollBar:vertical { background: #101720; width: 12px; margin: 2px; }
QScrollBar::handle:vertical { background: #344a61; border-radius: 5px; min-height: 25px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QProgressBar { background: #0c121a; border: 1px solid #29394c; border-radius: 5px; text-align: center; }
QProgressBar::chunk { background: #2184c5; border-radius: 4px; }
"""
