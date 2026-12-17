"""Main desktop window for IGI Community Studio 0.3.0."""
import json
from pathlib import Path
from PySide6.QtCore import Qt, QDir
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFileDialog, QTreeView, QFileSystemModel, QTabWidget, QPlainTextEdit,
    QMessageBox, QSplitter, QToolBar, QAbstractItemView, QLineEdit)
from modules.qvm_inspector import inspect_file, compare_files
from ui.theme import APP_STYLE


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("IGI Community Studio — 0.3.0")
        self.resize(1240, 800)
        self.setMinimumSize(900, 600)
        self.game_directory: Path | None = None
        self.last_inspection = None
        self.setStyleSheet(APP_STYLE)
        self._build_menu()
        self._build_toolbar()
        self._build_ui()
        self.statusBar().showMessage("Ready • Universal binary analysis • Read-only mode")

    def _build_menu(self):
        file_menu = self.menuBar().addMenu("&File")
        choose = QAction("Open game folder…", self)
        choose.triggered.connect(self.choose_folder)
        file_menu.addAction(choose)
        export_action = QAction("Export last analysis…", self)
        export_action.triggered.connect(self.export_report)
        file_menu.addAction(export_action)
        file_menu.addSeparator()
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        tools_menu = self.menuBar().addMenu("&Tools")
        compare_action = QAction("Compare two files…", self)
        compare_action.triggered.connect(self.compare_dialog)
        tools_menu.addAction(compare_action)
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
        inspect_action = QAction("🔎  Inspect Selected File", self)
        inspect_action.triggered.connect(self.inspect_selected)
        toolbar.addAction(inspect_action)
        toolbar.addSeparator()
        compare_action = QAction("⇄  Compare Files", self)
        compare_action.triggered.connect(self.compare_dialog)
        toolbar.addAction(compare_action)
        export_action = QAction("⬇  Export Report", self)
        export_action.triggered.connect(self.export_report)
        toolbar.addAction(export_action)

    def _build_ui(self):
        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(12, 12, 12, 12)
        header = QHBoxLayout()
        title_box = QVBoxLayout()
        title = QLabel("IGI COMMUNITY STUDIO")
        title.setStyleSheet("font-size: 20pt; font-weight: 700; color: #f2f5fa;")
        subtitle = QLabel("Universal binary research • Read-only tools for community creators")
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
        left_layout.addWidget(QLabel("FILES"))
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
            "Welcome to IGI Community Studio 0.3.0\n\n"
            "UNIVERSAL BINARY RESEARCH LAB\n"
            "• Inspect QVM, BIN, DAT, PAK, EXE, DLL and other files.\n"
            "• View a formatted hex dump with offsets and ASCII.\n"
            "• Extract and search printable ASCII strings.\n"
            "• Identify a small set of common file signatures.\n"
            "• Compare two files and export JSON or TXT reports.\n\n"
            "Signature matches are clues, not proof of a complete file format. "
            "Unknown formats remain unknown until documented.\n\n"
            "All operations are read-only; original files are never modified."
        )
        self.tabs.addTab(welcome, "Welcome")
        right_layout.addWidget(self.tabs)
        splitter.addWidget(left)
        splitter.addWidget(right)
        splitter.setSizes([330, 880])
        layout.addWidget(splitter, 1)
        self.setCentralWidget(root)

    def choose_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select a folder to explore")
        if not folder:
            return
        self.game_directory = Path(folder)
        root_index = self.file_model.setRootPath(folder)
        self.tree.setRootIndex(root_index)
        self.folder_button.setText("Change Folder")
        self.statusBar().showMessage(f"Browsing: {folder}")

    def _inspect_path(self, path: Path):
        try:
            info = inspect_file(path)
            self.last_inspection = info
            overview = QPlainTextEdit()
            overview.setReadOnly(True)
            overview.setPlainText(
                f"FILE: {info['name']}\nPATH: {info['path']}\n"
                f"SIZE: {info['size']:,} bytes\n"
                f"SHA-256: {info['sha256']}\n"
                f"SIGNATURE: {info['signature']}\n\n"
                "READ-ONLY ANALYSIS\n"
                "Signature identification checks a small set of common magic-byte patterns. "
                "It does not prove the full format or decode undocumented data."
            )

            hex_view = QPlainTextEdit()
            hex_view.setReadOnly(True)
            hex_view.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
            hex_view.setPlainText(info["hex_dump"])

            strings_page = QWidget()
            strings_layout = QVBoxLayout(strings_page)
            search_row = QHBoxLayout()
            search_box = QLineEdit()
            search_box.setPlaceholderText("Filter extracted strings…")
            count_label = QLabel(f"{len(info['strings'])} strings")
            search_row.addWidget(search_box, 1)
            search_row.addWidget(count_label)
            strings_layout.addLayout(search_row)
            strings_view = QPlainTextEdit()
            strings_view.setReadOnly(True)
            strings_view.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
            strings_layout.addWidget(strings_view)

            def refresh_strings(query=""):
                matches = [
                    item for item in info["strings"]
                    if query.casefold() in item["text"].casefold()
                ]
                strings_view.setPlainText("\n".join(
                    f"0x{item['offset']:08X}  (byte {item['offset']})  {item['text']}"
                    for item in matches
                ) or "No matching printable strings.")
                count_label.setText(f"{len(matches)} / {len(info['strings'])} strings")

            search_box.textChanged.connect(refresh_strings)
            refresh_strings()
            if info["strings_truncated"]:
                count_label.setText(f"First 2,000 strings loaded (limit reached)")

            file_tabs = QTabWidget()
            file_tabs.addTab(overview, "Overview")
            file_tabs.addTab(hex_view, "Hex Viewer")
            file_tabs.addTab(strings_page, "String Explorer")
            self.tabs.addTab(file_tabs, path.name[:28])
            self.tabs.setCurrentWidget(file_tabs)
            self.statusBar().showMessage(f"Analyzed read-only: {path}")
        except OSError as exc:
            QMessageBox.critical(self, "Could not read file", str(exc))

    def _on_file_double_clicked(self, index):
        path = Path(self.file_model.filePath(index))
        if path.is_file():
            self._inspect_path(path)

    def inspect_selected(self):
        index = self.tree.currentIndex()
        if not index.isValid():
            QMessageBox.information(self, "Select a file", "Choose a file in the file browser first.")
            return
        path = Path(self.file_model.filePath(index))
        if path.is_file():
            self._inspect_path(path)
        else:
            QMessageBox.information(self, "Select a file", "The selected item is a folder.")

    def compare_dialog(self):
        first, _ = QFileDialog.getOpenFileName(self, "Choose first file to compare")
        if not first:
            return
        second, _ = QFileDialog.getOpenFileName(self, "Choose second file to compare")
        if not second:
            return
        try:
            result = compare_files(first, second)
            offsets = ", ".join(f"0x{x:08X}" for x in result["first_differing_offsets"]) or "None in shared range"
            report = (
                f"FILE A: {first}\nSIZE: {result['first_size']:,} bytes\n"
                f"SHA-256: {result['first_sha256']}\n\n"
                f"FILE B: {second}\nSIZE: {result['second_size']:,} bytes\n"
                f"SHA-256: {result['second_sha256']}\n\n"
                f"IDENTICAL: {'YES' if result['identical'] else 'NO'}\n"
                f"First differing byte offsets (up to 100):\n{offsets}\n"
            )
            if result["more_differences_may_exist"]:
                report += "\nMore differing offsets may exist."
            if result["first_size"] != result["second_size"]:
                report += "\nThe files have different lengths."
            view = QPlainTextEdit()
            view.setReadOnly(True)
            view.setPlainText(report)
            self.tabs.addTab(view, "File Comparison")
            self.tabs.setCurrentWidget(view)
            self.statusBar().showMessage("File comparison complete • read-only")
        except OSError as exc:
            QMessageBox.critical(self, "Could not compare files", str(exc))

    def export_report(self):
        if not self.last_inspection:
            QMessageBox.information(self, "Nothing to export", "Inspect a file first.")
            return
        path, selected_filter = QFileDialog.getSaveFileName(
            self, "Export analysis report", f"{self.last_inspection['name']}_analysis",
            "JSON report (*.json);;Text report (*.txt)"
        )
        if not path:
            return
        try:
            if path.lower().endswith(".json") or "JSON" in selected_filter:
                if not path.lower().endswith(".json"):
                    path += ".json"
                Path(path).write_text(json.dumps(self.last_inspection, indent=2), encoding="utf-8")
            else:
                if not path.lower().endswith(".txt"):
                    path += ".txt"
                info = self.last_inspection
                lines = [
                    "IGI COMMUNITY STUDIO — BINARY ANALYSIS REPORT",
                    f"File: {info['name']}",
                    f"Path: {info['path']}",
                    f"Size: {info['size']} bytes",
                    f"SHA-256: {info['sha256']}",
                    f"Signature: {info['signature']}",
                    "", "HEX DUMP", info["hex_dump"], "", "PRINTABLE STRINGS"
                ]
                lines.extend(
                    f"0x{x['offset']:08X}  {x['text']}" for x in info["strings"]
                )
                Path(path).write_text("\n".join(lines), encoding="utf-8")
            self.statusBar().showMessage(f"Report exported: {path}")
        except OSError as exc:
            QMessageBox.critical(self, "Export failed", str(exc))

    def show_about(self):
        QMessageBox.about(
            self, "About IGI Community Studio",
            "IGI Community Studio 0.3.0\n\n"
            "An independent, open-source community toolkit. "
            "Not affiliated with or endorsed by the owners of Project IGI 2."
        )
