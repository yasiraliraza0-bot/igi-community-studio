"""Main window for IGI Community Studio 0.4.0 Binary Workbench."""
import json
from pathlib import Path
from PySide6.QtCore import Qt, QDir
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFileDialog, QTreeView, QFileSystemModel, QTabWidget, QPlainTextEdit,
    QMessageBox, QSplitter, QToolBar, QAbstractItemView, QLineEdit,
    QListWidget, QListWidgetItem, QProgressDialog
)
from modules.qvm_inspector import inspect_file, compare_files
from modules.analysis_history import AnalysisHistory
from ui.theme import APP_STYLE


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("IGI Community Studio — 0.4.0 Binary Workbench")
        self.resize(1280, 820)
        self.setMinimumSize(920, 620)
        self.game_directory = None
        self.last_inspection = None
        self.history = AnalysisHistory()
        self.setStyleSheet(APP_STYLE)
        self._build_menu()
        self._build_toolbar()
        self._build_ui()
        self.refresh_history()
        self.statusBar().showMessage("Ready • Binary Workbench • Read-only source analysis")

    def _build_menu(self):
        file_menu = self.menuBar().addMenu("&File")
        open_action = QAction("Open folder…", self)
        open_action.triggered.connect(self.choose_folder)
        file_menu.addAction(open_action)
        scan_action = QAction("Batch scan current folder…", self)
        scan_action.triggered.connect(self.batch_scan)
        file_menu.addAction(scan_action)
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
        history_action = QAction("Analysis history", self)
        history_action.triggered.connect(self.show_history)
        tools_menu.addAction(history_action)
        help_menu = self.menuBar().addMenu("&Help")
        about = QAction("About", self)
        about.triggered.connect(self.show_about)
        help_menu.addAction(about)

    def _build_toolbar(self):
        toolbar = QToolBar("Main toolbar")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        for label, callback in (
            ("📁 Open Folder", self.choose_folder),
            ("🔎 Inspect File", self.inspect_selected),
            ("▤ Batch Scan", self.batch_scan),
            ("⇄ Compare", self.compare_dialog),
            ("◷ History", self.show_history),
            ("⬇ Export", self.export_report),
        ):
            action = QAction(label, self)
            action.triggered.connect(callback)
            toolbar.addAction(action)

    def _build_ui(self):
        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(12, 12, 12, 12)
        header = QHBoxLayout()
        titles = QVBoxLayout()
        title = QLabel("IGI COMMUNITY STUDIO")
        title.setStyleSheet("font-size: 20pt; font-weight: 700; color: #f2f5fa;")
        subtitle = QLabel("BINARY WORKBENCH 0.4.0  •  Research, compare, search and document files")
        subtitle.setStyleSheet("color: #9eacbd;")
        titles.addWidget(title)
        titles.addWidget(subtitle)
        header.addLayout(titles)
        header.addStretch(1)
        self.folder_button = QPushButton("Choose Folder")
        self.folder_button.clicked.connect(self.choose_folder)
        header.addWidget(self.folder_button)
        layout.addLayout(header)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 12, 8, 0)
        left_layout.addWidget(QLabel("FILE EXPLORER"))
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
            "IGI COMMUNITY STUDIO — BINARY WORKBENCH 0.4.0\n\n"
            "UNIVERSAL FILE RESEARCH\n"
            "• Inspect QVM, BIN, DAT, PAK, EXE, DLL and other files.\n"
            "• Browse formatted hex with offsets and ASCII.\n"
            "• Extract and filter printable strings.\n"
            "• Detect selected common file signatures.\n"
            "• Compare files using SHA-256 and differing byte offsets.\n"
            "• Batch-scan a folder (up to 500 files, 64 MiB each).\n"
            "• Keep a local SQLite history and reopen old reports.\n"
            "• Export JSON and TXT reports.\n\n"
            "The database is stored in your Windows user profile under "
            ".igi_community_studio. Source files are only read, never modified.\n\n"
            "Signature detection is a hint, not complete format validation. "
            "This tool does not claim to decompile undocumented QVM files."
        )
        self.tabs.addTab(welcome, "Welcome")
        right_layout.addWidget(self.tabs)
        splitter.addWidget(left)
        splitter.addWidget(right)
        splitter.setSizes([330, 900])
        layout.addWidget(splitter, 1)
        self.setCentralWidget(root)

    def choose_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select a folder to explore")
        if not folder:
            return
        self.game_directory = Path(folder)
        self.tree.setRootIndex(self.file_model.setRootPath(folder))
        self.folder_button.setText("Change Folder")
        self.statusBar().showMessage(f"Browsing: {folder}")

    def _add_report_tab(self, info, tab_title=None):
        self.last_inspection = info
        overview = QPlainTextEdit()
        overview.setReadOnly(True)
        overview.setPlainText(
            f"FILE: {info['name']}\nPATH: {info['path']}\n"
            f"SIZE: {info['size']:,} bytes\nSHA-256: {info['sha256']}\n"
            f"SIGNATURE: {info['signature']}\n"
            f"PRINTABLE STRINGS: {len(info['strings'])}"
            f"{' (limit reached)' if info.get('strings_truncated') else ''}\n\n"
            "Read-only analysis. Signature identification is preliminary and does not "
            "prove the complete file format."
        )
        hex_view = QPlainTextEdit()
        hex_view.setReadOnly(True)
        hex_view.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        hex_view.setPlainText(info["hex_dump"])

        strings_page = QWidget()
        strings_layout = QVBoxLayout(strings_page)
        search_row = QHBoxLayout()
        search_box = QLineEdit()
        search_box.setPlaceholderText("Search extracted strings…")
        count_label = QLabel()
        search_row.addWidget(search_box, 1)
        search_row.addWidget(count_label)
        strings_layout.addLayout(search_row)
        strings_view = QPlainTextEdit()
        strings_view.setReadOnly(True)
        strings_view.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        strings_layout.addWidget(strings_view)

        def refresh_strings(query=""):
            matches = [item for item in info["strings"] if query.casefold() in item["text"].casefold()]
            strings_view.setPlainText("\n".join(
                f"0x{item['offset']:08X}  (byte {item['offset']})  {item['text']}"
                for item in matches
            ) or "No matching printable strings.")
            count_label.setText(f"{len(matches)} / {len(info['strings'])}")
        search_box.textChanged.connect(refresh_strings)
        refresh_strings()

        pages = QTabWidget()
        pages.addTab(overview, "Overview")
        pages.addTab(hex_view, "Hex Viewer")
        pages.addTab(strings_page, "String Explorer")
        self.tabs.addTab(pages, (tab_title or info["name"])[:28])
        self.tabs.setCurrentWidget(pages)

    def _inspect_path(self, path: Path, save_history=True):
        try:
            info = inspect_file(path)
            if save_history:
                self.history.add(info)
                self.refresh_history()
            self._add_report_tab(info)
            self.statusBar().showMessage(f"Analyzed read-only: {path}")
        except (OSError, PermissionError) as exc:
            QMessageBox.critical(self, "Could not read file", str(exc))

    def _on_file_double_clicked(self, index):
        path = Path(self.file_model.filePath(index))
        if path.is_file():
            self._inspect_path(path)

    def inspect_selected(self):
        index = self.tree.currentIndex()
        if not index.isValid():
            QMessageBox.information(self, "Select a file", "Choose a file in the explorer first.")
            return
        path = Path(self.file_model.filePath(index))
        if path.is_file():
            self._inspect_path(path)
        else:
            QMessageBox.information(self, "Select a file", "The selected item is a folder.")

    def batch_scan(self):
        if not self.game_directory or not self.game_directory.is_dir():
            QMessageBox.information(self, "Choose a folder", "Choose a folder before starting a batch scan.")
            return
        candidates = []
        for path in self.game_directory.rglob("*"):
            if path.is_file():
                try:
                    if path.stat().st_size <= 64 * 1024 * 1024:
                        candidates.append(path)
                except OSError:
                    continue
                if len(candidates) >= 500:
                    break
        if not candidates:
            QMessageBox.information(self, "No files found", "No readable files under the 64 MiB scan limit were found.")
            return
        progress = QProgressDialog("Scanning files read-only…", "Cancel", 0, len(candidates), self)
        progress.setWindowTitle("Batch Binary Scan")
        progress.setWindowModality(Qt.WindowModality.WindowModal)
        scanned = 0
        failed = 0
        for index, path in enumerate(candidates):
            if progress.wasCanceled():
                break
            progress.setValue(index)
            progress.setLabelText(f"Analyzing {path.name}")
            try:
                self.history.add(inspect_file(path))
                scanned += 1
            except (OSError, PermissionError, ValueError):
                failed += 1
        progress.setValue(len(candidates))
        self.refresh_history()
        self.statusBar().showMessage(f"Batch scan finished • {scanned} analyzed • {failed} skipped")
        QMessageBox.information(
            self, "Batch scan complete",
            f"Analyzed: {scanned}\nSkipped/unreadable: {failed}\n"
            f"Candidate limit: 500 files, maximum 64 MiB each.\n"
            "Original files were not changed."
        )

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
                f"FILE A: {first}\nSIZE: {result['first_size']:,} bytes\nSHA-256: {result['first_sha256']}\n\n"
                f"FILE B: {second}\nSIZE: {result['second_size']:,} bytes\nSHA-256: {result['second_sha256']}\n\n"
                f"IDENTICAL: {'YES' if result['identical'] else 'NO'}\n"
                f"First differing offsets (up to 100):\n{offsets}\n"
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
        except OSError as exc:
            QMessageBox.critical(self, "Could not compare files", str(exc))

    def refresh_history(self):
        if not hasattr(self, "history_list"):
            return
        query = self.history_search.text() if hasattr(self, "history_search") else ""
        self.history_list.clear()
        for row in self.history.list(query):
            label = (
                f"#{row['id']}  {Path(row['file_path']).name}  |  "
                f"{row['file_size']:,} bytes  |  {row['signature']}  |  {row['analyzed_at']}"
            )
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, row["id"])
            item.setToolTip(row["file_path"] + "\nSHA-256: " + row["sha256"])
            self.history_list.addItem(item)

    def show_history(self):
        if hasattr(self, "history_page"):
            self.tabs.setCurrentWidget(self.history_page)
            self.refresh_history()
            return
        self.history_page = QWidget()
        layout = QVBoxLayout(self.history_page)
        search_row = QHBoxLayout()
        self.history_search = QLineEdit()
        self.history_search.setPlaceholderText("Search history by path, hash or signature…")
        self.history_search.textChanged.connect(self.refresh_history)
        search_row.addWidget(self.history_search, 1)
        refresh = QPushButton("Refresh")
        refresh.clicked.connect(self.refresh_history)
        search_row.addWidget(refresh)
        layout.addLayout(search_row)
        self.history_list = QListWidget()
        self.history_list.itemDoubleClicked.connect(self.open_history_item)
        layout.addWidget(self.history_list)
        buttons = QHBoxLayout()
        open_button = QPushButton("Open Selected Report")
        open_button.clicked.connect(lambda: self.open_history_item(self.history_list.currentItem()))
        clear_button = QPushButton("Clear History")
        clear_button.clicked.connect(self.clear_history)
        buttons.addWidget(open_button)
        buttons.addStretch(1)
        buttons.addWidget(clear_button)
        layout.addLayout(buttons)
        self.tabs.addTab(self.history_page, "Analysis History")
        self.tabs.setCurrentWidget(self.history_page)
        self.refresh_history()

    def open_history_item(self, item):
        if item is None:
            return
        report = self.history.get_report(int(item.data(Qt.ItemDataRole.UserRole)))
        if report:
            self._add_report_tab(report, "History: " + report["name"])

    def clear_history(self):
        answer = QMessageBox.question(
            self, "Clear analysis history",
            "Delete all saved analysis records from the local database? Original files are unaffected.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.history.clear()
            self.refresh_history()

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
            info = self.last_inspection
            if path.lower().endswith(".json") or "JSON" in selected_filter:
                if not path.lower().endswith(".json"):
                    path += ".json"
                Path(path).write_text(json.dumps(info, indent=2), encoding="utf-8")
            else:
                if not path.lower().endswith(".txt"):
                    path += ".txt"
                lines = [
                    "IGI COMMUNITY STUDIO — BINARY ANALYSIS REPORT",
                    f"File: {info['name']}", f"Path: {info['path']}",
                    f"Size: {info['size']} bytes", f"SHA-256: {info['sha256']}",
                    f"Signature: {info['signature']}", "", "HEX DUMP", info["hex_dump"],
                    "", "PRINTABLE STRINGS"
                ]
                lines.extend(f"0x{x['offset']:08X}  {x['text']}" for x in info["strings"])
                Path(path).write_text("\n".join(lines), encoding="utf-8")
            self.statusBar().showMessage(f"Report exported: {path}")
        except OSError as exc:
            QMessageBox.critical(self, "Export failed", str(exc))

    def show_about(self):
        QMessageBox.about(
            self, "About IGI Community Studio",
            "IGI Community Studio 0.4.0 — Binary Workbench\n\n"
            "Independent open-source community software. Not affiliated with the owners of Project IGI 2."
        )
