"""Main desktop window for IGI Community Studio 0.2.0."""
from pathlib import Path
from PySide6.QtCore import Qt, QDir
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFileDialog, QTreeView, QFileSystemModel, QTabWidget, QPlainTextEdit,
    QMessageBox, QSplitter, QToolBar, QAbstractItemView)
from modules.qvm_inspector import inspect_file
from ui.theme import APP_STYLE


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("IGI Community Studio — 0.2.0")
        self.resize(1180, 760)
        self.setMinimumSize(850, 560)
        self.game_directory: Path | None = None
        self.setStyleSheet(APP_STYLE)
        self._build_menu()
        self._build_toolbar()
        self._build_ui()
        self.statusBar().showMessage("Ready • Read-only mode; original game files are protected")

    def _build_menu(self):
        file_menu = self.menuBar().addMenu("&File")
        choose = QAction("Open game folder…", self)
        choose.triggered.connect(self.choose_folder)
        file_menu.addAction(choose)
        file_menu.addSeparator()
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        help_menu = self.menuBar().addMenu("&Help")
        about = QAction("About", self)
        about.triggered.connect(self.show_about)
        help_menu.addAction(about)

    def _build_toolbar(self):
        toolbar = QToolBar("Main toolbar")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        open_action = QAction("📁  Open Game Folder", self)
        open_action.triggered.connect(self.choose_folder)
        toolbar.addAction(open_action)
        toolbar.addSeparator()
        inspect_action = QAction("🔎  Inspect Selected File", self)
        inspect_action.triggered.connect(self.inspect_selected)
        toolbar.addAction(inspect_action)

    def _build_ui(self):
        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(12, 12, 12, 12)
        header = QHBoxLayout()
        title_box = QVBoxLayout()
        title = QLabel("IGI COMMUNITY STUDIO")
        title.setStyleSheet("font-size: 20pt; font-weight: 700; color: #f2f5fa;")
        subtitle = QLabel("Open-source tools for exploring and creating Project IGI 2 community content")
        subtitle.setStyleSheet("color: #9eacbd;")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        header.addLayout(title_box)
        header.addStretch(1)
        self.folder_button = QPushButton("Choose Game Folder")
        self.folder_button.clicked.connect(self.choose_folder)
        header.addWidget(self.folder_button)
        layout.addLayout(header)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 12, 8, 0)
        left_layout.addWidget(QLabel("GAME FILES"))
        self.file_model = QFileSystemModel(self)
        self.file_model.setFilter(QDir.Filter.AllEntries | QDir.Filter.NoDotAndDotDot)
        self.file_model.setReadOnly(True)
        self.tree = QTreeView()
        self.tree.setModel(self.file_model)
        self.tree.setRootIsDecorated(True)
        self.tree.setAlternatingRowColors(True)
        self.tree.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        for column in (1, 2, 3):
            self.tree.hideColumn(column)
        self.tree.doubleClicked.connect(self._on_file_double_clicked)
        left_layout.addWidget(self.tree)

        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(8, 12, 0, 0)
        self.tabs = QTabWidget()
        welcome = QPlainTextEdit()
        welcome.setReadOnly(True)
        welcome.setPlainText(
            "Welcome to IGI Community Studio 0.2.0\n\n"
            "1. Choose your Project IGI 2 installation folder.\n"
            "2. Browse files in the left panel.\n"
            "3. Double-click a file or select it and choose Inspect Selected File.\n\n"
            "The inspector now includes a hex preview and generic printable-string extraction "
            "with byte offsets. This is not QVM decompilation or verified format decoding.\n\n"
            "This release only reads files. It does not patch, replace or delete game data."
        )
        self.tabs.addTab(welcome, "Welcome")
        right_layout.addWidget(self.tabs)
        splitter.addWidget(left)
        splitter.addWidget(right)
        splitter.setSizes([330, 820])
        layout.addWidget(splitter, 1)
        self.setCentralWidget(root)

    def choose_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Project IGI 2 game folder")
        if not folder:
            return
        self.game_directory = Path(folder)
        root_index = self.file_model.setRootPath(folder)
        self.tree.setRootIndex(root_index)
        self.folder_button.setText("Change Game Folder")
        self.statusBar().showMessage(f"Browsing: {folder}")

    def _inspect_path(self, path: Path):
        try:
            info = inspect_file(path)
            overview = QPlainTextEdit()
            overview.setReadOnly(True)
            overview.setPlainText(
                f"FILE: {info['name']}\n"
                f"SIZE: {info['size']:,} bytes\n"
                f"SHA-256: {info['sha256']}\n\n"
                "READ-ONLY INSPECTION\n"
                "The file has not been changed. The extension alone does not prove its format. "
                "No undocumented QVM decoding is claimed."
            )

            hex_view = QPlainTextEdit()
            hex_view.setReadOnly(True)
            hex_view.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
            hex_view.setPlainText(
                f"Offset 00000000\n{info['header_hex']}\n\n"
                f"Printable preview:\n{info['header_text']}\n\n"
                "Only the first 256 bytes are shown in this preview."
            )

            strings_view = QPlainTextEdit()
            strings_view.setReadOnly(True)
            strings_view.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
            if info["strings"]:
                lines = [
                    f"0x{item['offset']:08X}  (byte {item['offset']})  {item['text']}"
                    for item in info["strings"]
                ]
                strings_view.setPlainText(
                    f"PRINTABLE ASCII STRINGS: {len(lines)} shown\n"
                    "Offsets are positions in the original file. This is generic text extraction, "
                    "not a decoded script.\n\n" + "\n".join(lines)
                )
            else:
                strings_view.setPlainText(
                    "No printable ASCII strings of 4 or more characters were found."
                )

            file_tabs = QTabWidget()
            file_tabs.addTab(overview, "Overview")
            file_tabs.addTab(hex_view, "Hex + Text")
            file_tabs.addTab(strings_view, f"Strings ({len(info['strings'])})")
            self.tabs.addTab(file_tabs, path.name[:28])
            self.tabs.setCurrentWidget(file_tabs)
            self.statusBar().showMessage(f"Inspected read-only: {path}")
        except OSError as exc:
            QMessageBox.critical(self, "Could not read file", str(exc))

    def _on_file_double_clicked(self, index):
        path = Path(self.file_model.filePath(index))
        if path.is_file():
            self._inspect_path(path)

    def inspect_selected(self):
        index = self.tree.currentIndex()
        if not index.isValid():
            QMessageBox.information(self, "Select a file", "Choose a file in the game files panel first.")
            return
        path = Path(self.file_model.filePath(index))
        if path.is_file():
            self._inspect_path(path)
        else:
            QMessageBox.information(self, "Select a file", "The selected item is a folder.")

    def show_about(self):
        QMessageBox.about(
            self,
            "About IGI Community Studio",
            "IGI Community Studio 0.2.0\n\n"
            "An independent, open-source community toolkit. "
            "Not affiliated with or endorsed by the owners of Project IGI 2."
        )
