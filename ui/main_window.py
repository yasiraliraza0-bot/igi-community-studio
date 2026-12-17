"""Main window for IGI Community Studio 0.26.0 Workbench UI."""
import csv
import hashlib
import json
from pathlib import Path

from PySide6.QtCore import Qt, QDir, QSettings, QUrl
from PySide6.QtGui import QAction, QDesktopServices, QKeySequence, QPixmap
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFileDialog, QTreeView, QFileSystemModel, QTabWidget, QPlainTextEdit,
    QMessageBox, QSplitter, QToolBar, QAbstractItemView, QLineEdit,
    QListWidget, QListWidgetItem, QProgressDialog, QFrame,
    QTableWidget, QTableWidgetItem, QHeaderView, QMenu, QApplication, QComboBox,
    QDockWidget, QTreeWidget, QTreeWidgetItem
)

from modules.qvm_inspector import inspect_file, compare_files
from modules.analysis_history import AnalysisHistory
from modules.checksum_manifest import create_manifest, verify_manifest
from modules.asset_catalog import scan_assets
from ui.mod_project_dialog import ModProjectDialog
from ui.mission_designer_dialog import MissionDesignerDialog
from ui.mission_asset_workspace_dialog import MissionAssetWorkspaceDialog
from ui.asset_library_dialog import AssetLibraryDialog
from ui.mod_packaging_dialog import ModPackagingDialog
from ui.mod_catalog_dialog import ModCatalogDialog
from ui.mission_editor_studio_dialog import MissionEditorStudioDialog
from ui.campaign_editor_dialog import CampaignEditorDialog
from ui.creator_toolkit_dialog import CreatorToolkitDialog
from ui.mission_creation_suite_dialog import MissionCreationSuiteDialog
from ui.theme import APP_STYLE


APP_VERSION = "0.27.0"
MAX_SCAN_FILES = 500
MAX_SCAN_BYTES = 64 * 1024 * 1024


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"IGI Community Studio — {APP_VERSION}")
        self.resize(1440, 900)
        self.setMinimumSize(1080, 700)
        self.setAcceptDrops(True)
        self.settings = QSettings("IGICommunity", "IGICommunityStudio")
        self.game_directory = None
        self.last_inspection = None
        self.history = AnalysisHistory()
        self.inventory_rows = []
        self.setStyleSheet(APP_STYLE)
        self._build_menu()
        self._build_toolbar()
        self._build_ui()
        self._build_window_menu()
        self._restore_workspace()
        self.refresh_history()
        self.refresh_dashboard()
        self.statusBar().showMessage("Ready  •  Local workspace  •  Original files remain read-only")

    # ---------- Shell ----------
    def _build_menu(self):
        file_menu = self.menuBar().addMenu("&File")
        self._action(file_menu, "Open folder…", self.choose_folder, "Ctrl+O")
        self._action(file_menu, "Inspect file…", self.inspect_file_dialog, "Ctrl+I")
        self._action(file_menu, "Batch scan folder…", self.batch_scan, "Ctrl+B")
        self._action(file_menu, "Find duplicate files…", self.find_duplicates, "Ctrl+D")
        self._action(file_menu, "Export latest report…", self.export_report, "Ctrl+E")
        file_menu.addSeparator()
        self._action(file_menu, "Exit", self.close, "Alt+F4")

        tools_menu = self.menuBar().addMenu("&Tools")
        self._action(tools_menu, "Compare two files…", self.compare_dialog)
        self._action(tools_menu, "Build file inventory…", self.build_inventory)
        self._action(tools_menu, "Analysis history", self.show_history)
        tools_menu.addSeparator()
        self._action(tools_menu, "Copy last SHA-256", self.copy_last_hash)
        self._action(tools_menu, "Create integrity manifest…", self.create_integrity_manifest)
        self._action(tools_menu, "Verify integrity manifest…", self.verify_integrity_manifest)
        self._action(tools_menu, "Asset Browser…", self.show_asset_browser)
        self._action(tools_menu, "Mod Project Builder…", self.show_mod_project_builder)
        self._action(tools_menu, "Mission & Campaign Designer…", self.show_mission_designer)
        self._action(tools_menu, "Mission Editor Studio…", self.show_mission_editor_studio)
        self._action(tools_menu, "Visual Campaign Editor…", self.show_campaign_editor)
        self._action(tools_menu, "Mission Asset Workspace…", self.show_mission_asset_workspace)
        self._action(tools_menu, "Asset Library & Collections…", self.show_asset_library)
        self._action(tools_menu, "Mod Packaging Studio…", self.show_mod_packaging)
        self._action(tools_menu, "Community Mod Hub…", self.show_mod_catalog)
        self._action(tools_menu, "Creator & Modding Toolkit…", self.show_creator_toolkit)
        self._action(tools_menu, "Advanced Mission Creation Suite…", self.show_mission_creation_suite)

        help_menu = self.menuBar().addMenu("&Help")
        self._action(help_menu, "Keyboard shortcuts", self.show_shortcuts)
        self._action(help_menu, "About", self.show_about)

    def _build_window_menu(self):
        window_menu = self.menuBar().addMenu("&Window")
        window_menu.addAction(self.operations_dock.toggleViewAction())
        reset_action = QAction("Reset workspace layout", self)
        reset_action.triggered.connect(self.reset_workspace_layout)
        window_menu.addAction(reset_action)

    def reset_workspace_layout(self):
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.operations_dock)
        self.operations_dock.show()
        self.resizeDocks([self.operations_dock], [330], Qt.Orientation.Horizontal)

    def closeEvent(self, event):
        self.settings.setValue("window_geometry", self.saveGeometry())
        self.settings.setValue("window_state", self.saveState())
        super().closeEvent(event)

    def _action(self, menu, title, callback, shortcut=None):
        action = QAction(title, self)
        if shortcut:
            action.setShortcut(QKeySequence(shortcut))
        action.triggered.connect(callback)
        menu.addAction(action)
        return action

    def _build_toolbar(self):
        toolbar = QToolBar("Workbench")
        toolbar.setObjectName("MainToolbar")
        toolbar.setMovable(False)
        toolbar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
        self.addToolBar(toolbar)

        for label, callback in (
            ("Open Workspace", self.choose_folder),
            ("Inspect File", self.inspect_file_dialog),
            ("Batch Scan", self.batch_scan),
            ("Compare", self.compare_dialog),
        ):
            action = QAction(label, self)
            action.triggered.connect(callback)
            toolbar.addAction(action)

        toolbar.addSeparator()
        for label, callback in (
            ("History", self.show_history),
            ("Export Report", self.export_report),
        ):
            action = QAction(label, self)
            action.triggered.connect(callback)
            toolbar.addAction(action)

    def _build_ui(self):
        root = QWidget()
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        identity_bar = QFrame()
        identity_bar.setObjectName("IdentityBar")
        identity_layout = QHBoxLayout(identity_bar)
        identity_layout.setContentsMargins(14, 8, 14, 8)
        identity_layout.setSpacing(12)

        insignia = QLabel("IGI")
        insignia.setObjectName("StudioMark")
        insignia.setAlignment(Qt.AlignmentFlag.AlignCenter)
        identity_layout.addWidget(insignia)

        identity_text = QVBoxLayout()
        identity_text.setSpacing(1)
        title = QLabel("COMMUNITY STUDIO")
        title.setObjectName("StudioTitle")
        subtitle = QLabel("FIELD INTELLIGENCE  /  MOD RESEARCH SYSTEM")
        subtitle.setObjectName("StudioSubtitle")
        identity_text.addWidget(title)
        identity_text.addWidget(subtitle)
        identity_layout.addLayout(identity_text)
        identity_layout.addStretch(1)

        self.workspace_label = QLabel("NO WORKSPACE")
        self.workspace_label.setObjectName("WorkspacePath")
        self.workspace_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        identity_layout.addWidget(self.workspace_label)

        self.choose_button = QPushButton("OPEN WORKSPACE")
        self.choose_button.setObjectName("PrimaryButton")
        self.choose_button.clicked.connect(self.choose_folder)
        identity_layout.addWidget(self.choose_button)
        root_layout.addWidget(identity_bar)

        self.tabs = QTabWidget()
        self.tabs.setObjectName("WorkbenchTabs")
        self.tabs.setDocumentMode(True)
        root_layout.addWidget(self.tabs, 1)
        self.setCentralWidget(root)

        self._build_operations_dock()

    def _build_operations_dock(self):
        dock = QDockWidget("OPERATIONS", self)
        dock.setObjectName("OperationsDock")
        dock.setAllowedAreas(Qt.DockWidgetArea.LeftDockWidgetArea | Qt.DockWidgetArea.RightDockWidgetArea)
        dock.setFeatures(
            QDockWidget.DockWidgetFeature.DockWidgetMovable
            | QDockWidget.DockWidgetFeature.DockWidgetFloatable
            | QDockWidget.DockWidgetFeature.DockWidgetClosable
        )

        panel_tabs = QTabWidget()
        panel_tabs.setObjectName("OperationsTabs")
        panel_tabs.setDocumentMode(True)

        tool_page = QWidget()
        tool_layout = QVBoxLayout(tool_page)
        tool_layout.setContentsMargins(7, 8, 7, 7)
        tool_layout.setSpacing(7)
        tool_caption = QLabel("MODULE REGISTER")
        tool_caption.setObjectName("PanelHeader")
        tool_layout.addWidget(tool_caption)

        self.dashboard_tool_search = QLineEdit()
        self.dashboard_tool_search.setPlaceholderText("Find a module…")
        self.dashboard_tool_search.textChanged.connect(self._filter_dashboard_tools)
        tool_layout.addWidget(self.dashboard_tool_search)

        self.tool_tree = QTreeWidget()
        self.tool_tree.setObjectName("ModuleTree")
        self.tool_tree.setHeaderHidden(True)
        self.tool_tree.setRootIsDecorated(True)
        self.tool_tree.setAlternatingRowColors(False)
        self.tool_tree.setUniformRowHeights(True)
        self.tool_tree.itemDoubleClicked.connect(self._open_tool_tree_item)
        tool_layout.addWidget(self.tool_tree, 1)

        tool_groups = [
            ("FILE INTELLIGENCE", [
                ("Binary Inspector", "View metadata, hex bytes and printable strings.", self.inspect_file_dialog),
                ("Batch Scanner", "Record file analysis across the selected workspace.", self.batch_scan),
                ("Duplicate Finder", "Find identical files using SHA-256.", self.find_duplicates),
                ("File Comparator", "Compare two files and locate byte differences.", self.compare_dialog),
                ("File Inventory", "Export a workspace file inventory.", self.build_inventory),
                ("Research History", "Review saved local analysis reports.", self.show_history),
                ("Integrity Manifest", "Create a SHA-256 file manifest.", self.create_integrity_manifest),
                ("Verify Manifest", "Verify files against a saved manifest.", self.verify_integrity_manifest),
            ]),
            ("ASSET INTELLIGENCE", [
                ("Asset Browser", "Catalog supported local asset files.", self.show_asset_browser),
                ("Asset Library", "Tag, search and group local assets.", self.show_asset_library),
            ]),
            ("MOD DEVELOPMENT", [
                ("Mod Project Builder", "Create a structured mod workspace.", self.show_mod_project_builder),
                ("Mod Packaging Studio", "Validate release files and build packages.", self.show_mod_packaging),
                ("Community Mod Hub", "Maintain a local mod catalogue.", self.show_mod_catalog),
                ("Creator Toolkit", "Audit, compare and snapshot project files.", self.show_creator_toolkit),
            ]),
            ("MISSION DESIGN", [
                ("Mission Designer", "Plan mission structure and campaign flow.", self.show_mission_designer),
                ("Mission Editor", "Arrange zones, connections and objectives.", self.show_mission_editor_studio),
                ("Campaign Editor", "Organize mission sequences and branches.", self.show_campaign_editor),
                ("Mission Asset Workspace", "Assign local assets to mission plans.", self.show_mission_asset_workspace),
                ("Mission Analysis Suite", "Review map structure and connectivity.", self.show_mission_creation_suite),
            ]),
        ]

        self.dashboard_actions = {}
        for group_name, entries in tool_groups:
            group = QTreeWidgetItem([group_name])
            group.setFlags(Qt.ItemFlag.ItemIsEnabled)
            group.setExpanded(True)
            self.tool_tree.addTopLevelItem(group)
            for name, description, callback in entries:
                item = QTreeWidgetItem([name])
                item.setData(0, Qt.ItemDataRole.UserRole, name)
                item.setToolTip(0, description)
                group.addChild(item)
                self.dashboard_actions[name] = callback

        files_page = QWidget()
        files_layout = QVBoxLayout(files_page)
        files_layout.setContentsMargins(7, 8, 7, 7)
        files_layout.setSpacing(7)
        files_caption = QLabel("LOCAL FILE SYSTEM")
        files_caption.setObjectName("PanelHeader")
        files_layout.addWidget(files_caption)

        self.file_search = QLineEdit()
        self.file_search.setPlaceholderText("Filter files by name…")
        self.file_search.textChanged.connect(self._apply_file_filter)
        files_layout.addWidget(self.file_search)

        self.file_model = QFileSystemModel(self)
        self.file_model.setFilter(QDir.Filter.AllEntries | QDir.Filter.NoDotAndDotDot)
        self.file_model.setReadOnly(True)
        self.file_model.setNameFilterDisables(False)
        self.file_model.setNameFilters(["*"])
        self.tree = QTreeView()
        self.tree.setModel(self.file_model)
        self.tree.setRootIsDecorated(True)
        self.tree.setAlternatingRowColors(True)
        self.tree.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tree.setAnimated(False)
        self.tree.setUniformRowHeights(True)
        self.tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self._file_context_menu)
        self.tree.doubleClicked.connect(self._on_file_double_clicked)
        for column in (1, 2, 3):
            self.tree.hideColumn(column)
        files_layout.addWidget(self.tree, 1)

        file_actions = QHBoxLayout()
        inspect_selected = QPushButton("INSPECT")
        inspect_selected.clicked.connect(self.inspect_selected)
        file_actions.addWidget(inspect_selected)
        reveal = QPushButton("SHOW LOCATION")
        reveal.clicked.connect(self.reveal_selected)
        file_actions.addWidget(reveal)
        files_layout.addLayout(file_actions)

        panel_tabs.addTab(tool_page, "MODULES")
        panel_tabs.addTab(files_page, "FILES")
        dock.setWidget(panel_tabs)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, dock)
        self.operations_dock = dock

    def _build_dashboard(self):
        page = QWidget()
        page_layout = QVBoxLayout(page)
        page_layout.setContentsMargins(18, 15, 18, 14)
        page_layout.setSpacing(12)

        eyebrow = QLabel("OPERATIONS DESK     /     LOCAL SESSION")
        eyebrow.setObjectName("Eyebrow")
        page_layout.addWidget(eyebrow)

        title_row = QHBoxLayout()
        heading = QLabel("FIELD INTELLIGENCE")
        heading.setObjectName("PageTitle")
        title_row.addWidget(heading)
        title_row.addStretch(1)
        self.dashboard_summary = QLabel("NO ACTIVE WORKSPACE")
        self.dashboard_summary.setObjectName("SessionStamp")
        title_row.addWidget(self.dashboard_summary)
        page_layout.addLayout(title_row)

        intro = QLabel(
            "Research and organize community files. Source material is inspected locally and remains read-only."
        )
        intro.setObjectName("PageDescription")
        intro.setWordWrap(True)
        page_layout.addWidget(intro)

        readout = QFrame()
        readout.setObjectName("ReadoutStrip")
        readout_layout = QHBoxLayout(readout)
        readout_layout.setContentsMargins(0, 0, 0, 0)
        readout_layout.setSpacing(0)

        self.metric_workspace = QLabel("NOT SET")
        self.metric_analyses = QLabel("0")
        self.metric_last_file = QLabel("NONE")
        for caption, value in (
            ("ACTIVE WORKSPACE", self.metric_workspace),
            ("SAVED ANALYSES", self.metric_analyses),
            ("LAST INSPECTED FILE", self.metric_last_file),
        ):
            cell = QFrame()
            cell.setObjectName("ReadoutCell")
            cell_layout = QVBoxLayout(cell)
            cell_layout.setContentsMargins(12, 10, 12, 10)
            cell_layout.setSpacing(3)
            label = QLabel(caption)
            label.setObjectName("ReadoutLabel")
            value.setObjectName("ReadoutValue")
            value.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            cell_layout.addWidget(label)
            cell_layout.addWidget(value)
            readout_layout.addWidget(cell, 1)
        page_layout.addWidget(readout)

        body = QSplitter(Qt.Orientation.Horizontal)
        body.setChildrenCollapsible(False)

        recent_panel = QFrame()
        recent_panel.setObjectName("WorkPanel")
        recent_layout = QVBoxLayout(recent_panel)
        recent_layout.setContentsMargins(12, 11, 12, 10)
        recent_layout.setSpacing(8)
        recent_header = QHBoxLayout()
        recent_title = QLabel("RECENT INTELLIGENCE")
        recent_title.setObjectName("PanelHeader")
        recent_header.addWidget(recent_title)
        recent_header.addStretch(1)
        history_link = QPushButton("OPEN ARCHIVE")
        history_link.clicked.connect(self.show_history)
        recent_header.addWidget(history_link)
        recent_layout.addLayout(recent_header)

        self.dashboard_recent = QListWidget()
        self.dashboard_recent.setObjectName("RecentList")
        self.dashboard_recent.setAlternatingRowColors(True)
        self.dashboard_recent.itemDoubleClicked.connect(self._open_dashboard_recent)
        recent_layout.addWidget(self.dashboard_recent, 1)

        limits_panel = QFrame()
        limits_panel.setObjectName("WorkPanel")
        limits_layout = QVBoxLayout(limits_panel)
        limits_layout.setContentsMargins(12, 11, 12, 10)
        limits_layout.setSpacing(9)
        limits_title = QLabel("SYSTEM BOUNDARIES")
        limits_title.setObjectName("PanelHeader")
        limits_layout.addWidget(limits_title)

        boundaries = [
            ("01", "SOURCE ACCESS", "Original game and mod files are inspected, not patched."),
            ("02", "LOCAL STORAGE", "Analysis history and workspace settings stay on this PC."),
            ("03", "FORMAT SUPPORT", "Binary inspection is generic; proprietary formats are not decoded."),
            ("04", "RELEASE OUTPUT", "Packages contain selected project files and generated manifests."),
        ]
        for code, label_text, detail_text in boundaries:
            row = QFrame()
            row.setObjectName("BoundaryRow")
            row_layout = QVBoxLayout(row)
            row_layout.setContentsMargins(8, 6, 8, 6)
            row_layout.setSpacing(2)
            line = QHBoxLayout()
            number = QLabel(code)
            number.setObjectName("BoundaryCode")
            label = QLabel(label_text)
            label.setObjectName("BoundaryTitle")
            line.addWidget(number)
            line.addWidget(label, 1)
            row_layout.addLayout(line)
            detail = QLabel(detail_text)
            detail.setObjectName("BoundaryDetail")
            detail.setWordWrap(True)
            row_layout.addWidget(detail)
            limits_layout.addWidget(row)

        limits_layout.addStretch(1)
        body.addWidget(recent_panel)
        body.addWidget(limits_panel)
        body.setSizes([760, 420])
        page_layout.addWidget(body, 1)

        footer = QLabel("IGI COMMUNITY STUDIO  /  INDEPENDENT COMMUNITY SOFTWARE  /  NOT AFFILIATED WITH THE GAME RIGHTS HOLDERS")
        footer.setObjectName("FooterStamp")
        page_layout.addWidget(footer)

        self.tabs.addTab(page, "OPERATIONS")
        self.dashboard_page = page

    def _filter_dashboard_tools(self, query):
        needle = query.strip().casefold()
        for index in range(self.tool_tree.topLevelItemCount()):
            group = self.tool_tree.topLevelItem(index)
            group_visible = False
            for child_index in range(group.childCount()):
                child = group.child(child_index)
                visible = needle in child.text(0).casefold()
                child.setHidden(not visible)
                group_visible = group_visible or visible
            group.setHidden(not group_visible)

    def _open_tool_tree_item(self, item, column=0):
        name = item.data(0, Qt.ItemDataRole.UserRole)
        callback = self.dashboard_actions.get(name) if name else None
        if callback:
            callback()

    def refresh_dashboard(self):
        if not hasattr(self, "dashboard_recent"):
            return
        rows = self.history.list("", limit=500)
        self.metric_workspace.setText(self.game_directory.name.upper() if self.game_directory else "NOT SET")
        self.metric_analyses.setText(str(len(rows)))
        self.metric_last_file.setText(Path(rows[0]["file_path"]).name if rows else "NONE")
        self.dashboard_summary.setText(
            f"SESSION  /  {self.game_directory.name.upper() if self.game_directory else 'NO WORKSPACE'}"
        )
        self.dashboard_recent.clear()
        for row in rows[:12]:
            item = QListWidgetItem(
                f"{Path(row['file_path']).name}    |    {row['signature']}    |    {row['analyzed_at']}"
            )
            item.setData(Qt.ItemDataRole.UserRole, row["id"])
            item.setToolTip(row["file_path"] + "\nSHA-256: " + row["sha256"])
            self.dashboard_recent.addItem(item)

    def _open_dashboard_recent(self, item):
        report = self.history.get_report(int(item.data(Qt.ItemDataRole.UserRole)))
        if report:
            self._add_report_tab(report, "RESEARCH: " + report["name"])

    # ---------- Workspace and explorer ----------
    def _restore_workspace(self):
        geometry = self.settings.value("window_geometry")
        state = self.settings.value("window_state")
        if geometry:
            self.restoreGeometry(geometry)
        if state:
            self.restoreState(state)
        saved = self.settings.value("workspace_path", "", str)
        if saved and Path(saved).is_dir():
            self._set_workspace(saved)

    def choose_folder(self):
        start = str(self.game_directory) if self.game_directory else str(Path.home())
        folder = QFileDialog.getExistingDirectory(self, "Choose IGI or mod workspace", start)
        if folder:
            self._set_workspace(folder)

    def _set_workspace(self, folder):
        self.game_directory = Path(folder)
        self.tree.setRootIndex(self.file_model.setRootPath(folder))
        self.settings.setValue("workspace_path", folder)
        self.workspace_label.setText(self.game_directory.name.upper())
        self.choose_button.setText("CHANGE WORKSPACE")
        self.statusBar().showMessage(f"Workspace opened: {folder}")
        self.refresh_dashboard()

    def _apply_file_filter(self, query):
        pattern = f"*{query.strip()}*" if query.strip() else "*"
        self.file_model.setNameFilters([pattern])

    def _selected_path(self):
        index = self.tree.currentIndex()
        if not index.isValid():
            return None
        return Path(self.file_model.filePath(index))

    def _file_context_menu(self, position):
        path = self._selected_path()
        if not path:
            return
        menu = QMenu(self)
        inspect_action = menu.addAction("Inspect file")
        reveal_action = menu.addAction("Open containing folder")
        copy_action = menu.addAction("Copy full path")
        chosen = menu.exec(self.tree.viewport().mapToGlobal(position))
        if chosen == inspect_action and path.is_file():
            self._inspect_path(path)
        elif chosen == reveal_action:
            self._reveal_path(path)
        elif chosen == copy_action:
            QApplication.clipboard().setText(str(path))

    def _reveal_path(self, path):
        target = path if path.is_dir() else path.parent
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(target)))

    def reveal_selected(self):
        path = self._selected_path()
        if path:
            self._reveal_path(path)

    def _on_file_double_clicked(self, index):
        path = Path(self.file_model.filePath(index))
        if path.is_file():
            self._inspect_path(path)

    def inspect_selected(self):
        path = self._selected_path()
        if not path:
            QMessageBox.information(self, "Select a file", "Choose a file in the workspace explorer first.")
        elif path.is_file():
            self._inspect_path(path)
        else:
            QMessageBox.information(self, "Select a file", "The selected item is a folder.")

    def inspect_file_dialog(self):
        start = str(self.game_directory) if self.game_directory else str(Path.home())
        filename, _ = QFileDialog.getOpenFileName(self, "Choose a file to inspect", start)
        if filename:
            self._inspect_path(Path(filename))

    # ---------- Inspection ----------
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
            "This is read-only, format-agnostic analysis. Signature identification is a preliminary hint, "
            "not proof of a complete file format."
        )
        hex_view = QPlainTextEdit()
        hex_view.setReadOnly(True)
        hex_view.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        hex_view.setPlainText(info["hex_dump"])

        strings_page = QWidget()
        strings_layout = QVBoxLayout(strings_page)
        search_row = QHBoxLayout()
        search_box = QLineEdit()
        search_box.setPlaceholderText("Filter extracted ASCII strings…")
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
                f"0x{item['offset']:08X}  (byte {item['offset']})  {item['text']}" for item in matches
            ) or "No matching printable strings.")
            count_label.setText(f"{len(matches)} / {len(info['strings'])}")
        search_box.textChanged.connect(refresh_strings)
        refresh_strings()

        pages = QTabWidget()
        pages.addTab(overview, "Overview")
        pages.addTab(hex_view, "Hex Viewer")
        pages.addTab(strings_page, "String Explorer")
        self._add_string_export_controls(strings_layout, info)
        self.tabs.addTab(pages, (tab_title or info["name"])[:28])
        self.tabs.setCurrentWidget(pages)
        self.refresh_dashboard()

    def _inspect_path(self, path: Path, save_history=True):
        try:
            info = inspect_file(path)
            if save_history:
                self.history.add(info)
                self.refresh_history()
            self._add_report_tab(info)
            self.statusBar().showMessage(f"Inspected read-only: {path}")
        except (OSError, PermissionError, ValueError) as exc:
            QMessageBox.critical(self, "Could not inspect file", str(exc))

    # ---------- Batch and duplicate research ----------
    def _scan_candidates(self):
        if not self.game_directory or not self.game_directory.is_dir():
            QMessageBox.information(self, "Choose a workspace", "Choose a folder before starting this operation.")
            return []
        candidates = []
        skipped_large = 0
        for path in self.game_directory.rglob("*"):
            if path.is_file():
                try:
                    if path.stat().st_size <= MAX_SCAN_BYTES:
                        candidates.append(path)
                    else:
                        skipped_large += 1
                except OSError:
                    continue
                if len(candidates) >= MAX_SCAN_FILES:
                    break
        return candidates, skipped_large

    def batch_scan(self):
        result = self._scan_candidates()
        if not result:
            return
        candidates, skipped_large = result
        if not candidates:
            QMessageBox.information(self, "No files found", "No files under the 64 MiB scan limit were found.")
            return
        progress = QProgressDialog("Scanning files without modifying them…", "Cancel", 0, len(candidates), self)
        progress.setWindowTitle("Workspace Batch Scan")
        progress.setWindowModality(Qt.WindowModality.WindowModal)
        scanned = failed = 0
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
        self.refresh_dashboard()
        self.statusBar().showMessage(f"Batch scan finished • {scanned} analyzed • {failed} skipped")
        QMessageBox.information(
            self, "Batch scan finished",
            f"Analyzed: {scanned}\nUnreadable: {failed}\nOversized skipped: {skipped_large}\n"
            f"Candidate cap: {MAX_SCAN_FILES} files, {MAX_SCAN_BYTES // (1024 * 1024)} MiB each.\n"
            "Original files were not changed."
        )

    @staticmethod
    def _sha256_file(path):
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()

    def find_duplicates(self):
        result = self._scan_candidates()
        if not result:
            return
        candidates, skipped_large = result
        if not candidates:
            QMessageBox.information(self, "No files found", "No files under the 64 MiB limit were found.")
            return
        progress = QProgressDialog("Hashing files to find exact duplicates…", "Cancel", 0, len(candidates), self)
        progress.setWindowTitle("Duplicate Finder")
        progress.setWindowModality(Qt.WindowModality.WindowModal)
        groups = {}
        failed = 0
        for index, path in enumerate(candidates):
            if progress.wasCanceled():
                break
            progress.setValue(index)
            progress.setLabelText(f"Fingerprinting {path.name}")
            try:
                key = (path.stat().st_size, self._sha256_file(path))
                groups.setdefault(key, []).append(str(path))
            except OSError:
                failed += 1
        progress.setValue(len(candidates))
        duplicates = [(size, digest, paths) for (size, digest), paths in groups.items() if len(paths) > 1]
        page = QWidget()
        layout = QVBoxLayout(page)
        summary = QLabel(
            f"Found {len(duplicates)} duplicate groups • {sum(len(x[2]) for x in duplicates)} matching files • "
            f"{failed} unreadable • {skipped_large} oversized skipped"
        )
        summary.setObjectName("SectionTitle")
        layout.addWidget(summary)
        table = QTableWidget(0, 3)
        table.setHorizontalHeaderLabels(["Size", "SHA-256", "Matching file paths"])
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        for size, digest, paths in duplicates:
            row = table.rowCount()
            table.insertRow(row)
            table.setItem(row, 0, QTableWidgetItem(f"{size:,} bytes"))
            table.setItem(row, 1, QTableWidgetItem(digest))
            table.setItem(row, 2, QTableWidgetItem("\n".join(paths)))
        layout.addWidget(table)
        note = QLabel("Exact duplicates are identified by matching file size and SHA-256. No files are deleted.")
        note.setObjectName("MutedText")
        layout.addWidget(note)
        self.tabs.addTab(page, "Duplicate Finder")
        self.tabs.setCurrentWidget(page)
        self.inventory_rows = [
            {"size": size, "sha256": digest, "paths": paths}
            for size, digest, paths in duplicates
        ]
        self.statusBar().showMessage(f"Duplicate scan complete • {len(duplicates)} duplicate groups")


    # ---------- Asset browser ----------
    def show_asset_browser(self):
        if not self.game_directory or not self.game_directory.is_dir():
            QMessageBox.information(self, "Choose a workspace", "Choose a workspace folder first.")
            return
        if hasattr(self, "asset_page"):
            self.tabs.setCurrentWidget(self.asset_page)
            self.refresh_asset_browser()
            return
        self.asset_page = QWidget()
        layout = QVBoxLayout(self.asset_page)
        heading = QLabel("ASSET BROWSER  /  LOCAL MEDIA CATALOG")
        heading.setObjectName("SectionTitle")
        layout.addWidget(heading)
        controls = QHBoxLayout()
        self.asset_search = QLineEdit()
        self.asset_search.setPlaceholderText("Search by filename or relative path…")
        self.asset_search.textChanged.connect(self._filter_asset_rows)
        controls.addWidget(self.asset_search, 1)
        self.asset_type = QComboBox()
        self.asset_type.addItems(["All assets", "Images", "Textures", "Audio", "3D models"])
        self.asset_type.currentTextChanged.connect(self._filter_asset_rows)
        controls.addWidget(self.asset_type)
        refresh = QPushButton("Scan Workspace")
        refresh.clicked.connect(self.refresh_asset_browser)
        controls.addWidget(refresh)
        layout.addLayout(controls)
        split = QSplitter(Qt.Orientation.Horizontal)
        self.asset_table = QTableWidget(0, 4)
        self.asset_table.setHorizontalHeaderLabels(["File", "Category", "Size", "Relative path"])
        self.asset_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.asset_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.asset_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.asset_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.asset_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.asset_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.asset_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.asset_table.cellClicked.connect(self._preview_asset_row)
        split.addWidget(self.asset_table)
        preview_panel = QFrame()
        preview_layout = QVBoxLayout(preview_panel)
        self.asset_preview = QLabel("Select an asset to inspect it.")
        self.asset_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.asset_preview.setMinimumWidth(240)
        self.asset_preview.setWordWrap(True)
        self.asset_preview.setObjectName("Panel")
        self.asset_details = QPlainTextEdit()
        self.asset_details.setReadOnly(True)
        self.asset_details.setMaximumHeight(180)
        preview_layout.addWidget(self.asset_preview, 1)
        preview_layout.addWidget(self.asset_details)
        open_file = QPushButton("Open Selected File")
        open_file.clicked.connect(self._open_selected_asset)
        preview_layout.addWidget(open_file)
        split.addWidget(preview_panel)
        split.setSizes([700, 300])
        layout.addWidget(split, 1)
        self.asset_rows = []
        self.tabs.addTab(self.asset_page, "Asset Browser")
        self.tabs.setCurrentWidget(self.asset_page)
        self.refresh_asset_browser()

    def refresh_asset_browser(self):
        if not self.game_directory or not hasattr(self, "asset_table"):
            return
        try:
            result = scan_assets(self.game_directory)
            self.asset_rows = result["assets"]
            self._filter_asset_rows()
            self.statusBar().showMessage(
                f"Asset catalog scanned • {result['count']} assets • "
                f"{result['skipped']} skipped • capped at {result['limit']}"
            )
        except OSError as exc:
            QMessageBox.critical(self, "Asset scan failed", str(exc))

    def _filter_asset_rows(self, *_):
        if not hasattr(self, "asset_table"):
            return
        query = self.asset_search.text().casefold().strip()
        selected_type = self.asset_type.currentText()
        categories = {"Images": "image", "Textures": "texture", "Audio": "audio", "3D models": "model"}
        wanted = categories.get(selected_type)
        rows = [
            item for item in self.asset_rows
            if (not wanted or item["category"] == wanted)
            and (not query or query in item["name"].casefold() or query in item["relative_path"].casefold())
        ]
        self.asset_table.setRowCount(len(rows))
        self.asset_visible_rows = rows
        for row, item in enumerate(rows):
            self.asset_table.setItem(row, 0, QTableWidgetItem(item["name"]))
            self.asset_table.setItem(row, 1, QTableWidgetItem(item["category"].title()))
            self.asset_table.setItem(row, 2, QTableWidgetItem(f'{item["size"]:,} bytes'))
            self.asset_table.setItem(row, 3, QTableWidgetItem(item["relative_path"]))
        self.asset_preview.setPixmap(QPixmap())
        self.asset_preview.setText(f"{len(rows)} matching assets")
        self.asset_details.clear()

    def _preview_asset_row(self, row, _column):
        if row < 0 or row >= len(getattr(self, "asset_visible_rows", [])):
            return
        item = self.asset_visible_rows[row]
        path = Path(item["path"])
        self.asset_details.setPlainText(
            f"Name: {item['name']}\nCategory: {item['category']}\n"
            f"Size: {item['size']:,} bytes\nType: {item['extension'] or '(none)'}\n"
            f"Modified: {item['modified']}\nRelative path: {item['relative_path']}\n\n"
            "Preview depends on the image formats supported by Qt. Proprietary formats are listed "
            "even when no preview decoder is available."
        )
        self.asset_preview.setPixmap(QPixmap())
        if item["category"] in ("image", "texture"):
            pixmap = QPixmap(str(path))
            if not pixmap.isNull():
                self.asset_preview.setText("")
                self.asset_preview.setPixmap(pixmap.scaled(
                    360, 360, Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                ))
            else:
                self.asset_preview.setText("No built-in preview for this image/texture format.")
        else:
            self.asset_preview.setText(
                "Audio asset" if item["category"] == "audio" else
                "3D model asset" if item["category"] == "model" else "Asset selected"
            )

    def _open_selected_asset(self):
        row = self.asset_table.currentRow() if hasattr(self, "asset_table") else -1
        if row < 0 or row >= len(getattr(self, "asset_visible_rows", [])):
            QMessageBox.information(self, "Select an asset", "Select an asset row first.")
            return
        path = Path(self.asset_visible_rows[row]["path"])
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))

    # ---------- Inventory and compare ----------
    def build_inventory(self):
        result = self._scan_candidates()
        if not result:
            return
        candidates, skipped_large = result
        rows = []
        progress = QProgressDialog("Building workspace inventory…", "Cancel", 0, len(candidates), self)
        progress.setWindowTitle("File Inventory")
        progress.setWindowModality(Qt.WindowModality.WindowModal)
        for index, path in enumerate(candidates):
            if progress.wasCanceled():
                break
            progress.setValue(index)
            try:
                stat = path.stat()
                rows.append({
                    "name": path.name, "relative_path": str(path.relative_to(self.game_directory)),
                    "extension": path.suffix.lower() or "(none)", "size": stat.st_size,
                    "modified": stat.st_mtime,
                })
            except OSError:
                continue
        progress.setValue(len(candidates))
        self.inventory_rows = rows
        page = QWidget()
        layout = QVBoxLayout(page)
        top = QHBoxLayout()
        title = QLabel(f"FILE INVENTORY  •  {len(rows)} files  •  {skipped_large} oversized skipped")
        title.setObjectName("SectionTitle")
        top.addWidget(title)
        top.addStretch(1)
        export = QPushButton("Export CSV…")
        export.clicked.connect(self.export_inventory)
        top.addWidget(export)
        layout.addLayout(top)
        table = QTableWidget(len(rows), 4)
        table.setHorizontalHeaderLabels(["File name", "Relative path", "Type", "Size"])
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        for row, item in enumerate(rows):
            table.setItem(row, 0, QTableWidgetItem(item["name"]))
            table.setItem(row, 1, QTableWidgetItem(item["relative_path"]))
            table.setItem(row, 2, QTableWidgetItem(item["extension"]))
            table.setItem(row, 3, QTableWidgetItem(f'{item["size"]:,}'))
        layout.addWidget(table)
        self.tabs.addTab(page, "File Inventory")
        self.tabs.setCurrentWidget(page)
        self.statusBar().showMessage(f"Inventory built • {len(rows)} files")

    def export_inventory(self):
        if not self.inventory_rows:
            QMessageBox.information(self, "No inventory", "Build an inventory or duplicate report first.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export inventory", "igi_file_inventory.csv", "CSV files (*.csv)")
        if not path:
            return
        try:
            if not path.lower().endswith(".csv"):
                path += ".csv"
            with open(path, "w", newline="", encoding="utf-8-sig") as stream:
                writer = csv.DictWriter(stream, fieldnames=list(self.inventory_rows[0].keys()))
                writer.writeheader()
                writer.writerows(self.inventory_rows)
            self.statusBar().showMessage(f"CSV exported: {path}")
        except OSError as exc:
            QMessageBox.critical(self, "Export failed", str(exc))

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

    # ---------- History and export ----------
    def refresh_history(self):
        if not hasattr(self, "history_list"):
            return
        query = self.history_search.text()
        self.history_list.clear()
        for row in self.history.list(query):
            label = (
                f"#{row['id']}   {Path(row['file_path']).name}   •   "
                f"{row['file_size']:,} bytes   •   {row['signature']}   •   {row['analyzed_at']}"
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
        heading = QLabel("ANALYSIS HISTORY")
        heading.setObjectName("SectionTitle")
        layout.addWidget(heading)
        search_row = QHBoxLayout()
        self.history_search = QLineEdit()
        self.history_search.setPlaceholderText("Search by filename, folder, SHA-256 or signature…")
        self.history_search.textChanged.connect(self.refresh_history)
        search_row.addWidget(self.history_search, 1)
        refresh = QPushButton("Refresh")
        refresh.clicked.connect(self.refresh_history)
        search_row.addWidget(refresh)
        layout.addLayout(search_row)
        self.history_list = QListWidget()
        self.history_list.itemDoubleClicked.connect(self.open_history_item)
        layout.addWidget(self.history_list, 1)
        buttons = QHBoxLayout()
        open_button = QPushButton("Open Selected Report")
        open_button.clicked.connect(lambda: self.open_history_item(self.history_list.currentItem()))
        buttons.addWidget(open_button)
        buttons.addStretch(1)
        clear_button = QPushButton("Clear History")
        clear_button.clicked.connect(self.clear_history)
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
            "Delete saved analysis records from this PC? Original game files are unaffected.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.history.clear()
            self.refresh_history()
            self.refresh_dashboard()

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

    def copy_last_hash(self):
        if not self.last_inspection:
            QMessageBox.information(self, "No hash available", "Inspect a file first.")
            return
        QApplication.clipboard().setText(self.last_inspection["sha256"])
        self.statusBar().showMessage("SHA-256 copied to clipboard")


    def _add_string_export_controls(self, layout, info):
        row = QHBoxLayout()
        export_txt = QPushButton("Export strings as TXT…")
        export_csv = QPushButton("Export strings as CSV…")
        export_txt.clicked.connect(lambda: self._export_strings(info, "txt"))
        export_csv.clicked.connect(lambda: self._export_strings(info, "csv"))
        row.addWidget(export_txt)
        row.addWidget(export_csv)
        row.addStretch(1)
        layout.addLayout(row)

    def _export_strings(self, info, kind):
        if not info.get("strings"):
            QMessageBox.information(self, "No strings", "There are no extracted strings to export.")
            return
        if kind == "csv":
            path, _ = QFileDialog.getSaveFileName(self, "Export extracted strings", f"{info['name']}_strings.csv", "CSV files (*.csv)")
        else:
            path, _ = QFileDialog.getSaveFileName(self, "Export extracted strings", f"{info['name']}_strings.txt", "Text files (*.txt)")
        if not path:
            return
        try:
            if kind == "csv":
                if not path.lower().endswith(".csv"):
                    path += ".csv"
                with open(path, "w", newline="", encoding="utf-8-sig") as stream:
                    writer = csv.DictWriter(stream, fieldnames=["offset", "text"])
                    writer.writeheader()
                    writer.writerows(info["strings"])
            else:
                if not path.lower().endswith(".txt"):
                    path += ".txt"
                lines = [f"Extracted strings from: {info['path']}", f"SHA-256: {info['sha256']}", ""]
                lines.extend(f"0x{item['offset']:08X}  {item['text']}" for item in info["strings"])
                Path(path).write_text("\n".join(lines), encoding="utf-8")
            self.statusBar().showMessage(f"Strings exported: {path}")
        except OSError as exc:
            QMessageBox.critical(self, "String export failed", str(exc))

    def create_integrity_manifest(self):
        if not self.game_directory or not self.game_directory.is_dir():
            QMessageBox.information(self, "Choose a workspace", "Choose a workspace folder first.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save integrity manifest", "igi_integrity_manifest.json", "JSON manifest (*.json)"
        )
        if not path:
            return
        try:
            result = create_manifest(self.game_directory, path)
            QMessageBox.information(
                self, "Integrity manifest created",
                f"Manifest saved.\nFiles recorded: {result['file_count']}\n"
                f"Skipped: {result['skipped']}\n\n"
                "The manifest stores relative paths, sizes and SHA-256 hashes. "
                "It does not modify the source files."
            )
            self.statusBar().showMessage(f"Integrity manifest created: {path}")
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Manifest creation failed", str(exc))

    def verify_integrity_manifest(self):
        path, _ = QFileDialog.getOpenFileName(self, "Choose integrity manifest", "", "JSON manifest (*.json)")
        if not path:
            return
        try:
            result = verify_manifest(path)
            page = QWidget()
            layout = QVBoxLayout(page)
            heading = QLabel(
                f"INTEGRITY CHECK  •  {result['matched']} matched  •  "
                f"{result['changed']} changed  •  {result['missing']} missing"
            )
            heading.setObjectName("SectionTitle")
            layout.addWidget(heading)
            table = QTableWidget(len(result["results"]), 3)
            table.setHorizontalHeaderLabels(["Status", "Relative path", "Details"])
            table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
            table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
            table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
            table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
            for row, item in enumerate(result["results"]):
                table.setItem(row, 0, QTableWidgetItem(item["status"]))
                table.setItem(row, 1, QTableWidgetItem(item["path"]))
                table.setItem(row, 2, QTableWidgetItem(item["details"]))
            layout.addWidget(table)
            self.tabs.addTab(page, "Integrity Check")
            self.tabs.setCurrentWidget(page)
            self.statusBar().showMessage("Integrity verification completed")
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            QMessageBox.critical(self, "Manifest verification failed", str(exc))

    def show_mod_project_builder(self):
        suggested = str(self.game_directory.parent / "IGI-Mod-Projects") if self.game_directory else None
        ModProjectDialog(self, suggested_parent=suggested).exec()

    def show_mission_designer(self):
        suggested = str(self.game_directory / "designs") if self.game_directory else None
        MissionDesignerDialog(self, suggested_folder=suggested).exec()

    def show_mission_editor_studio(self):
        suggested = str(self.game_directory / "designs") if self.game_directory else None
        MissionEditorStudioDialog(self, suggested_folder=suggested).exec()

    def show_campaign_editor(self):
        suggested = str(self.game_directory / "designs") if self.game_directory else None
        CampaignEditorDialog(self, suggested_folder=suggested).exec()

    def show_mission_asset_workspace(self):
        suggested = str(self.game_directory) if self.game_directory else None
        MissionAssetWorkspaceDialog(self, suggested_root=suggested).exec()

    def show_asset_library(self):
        suggested = str(self.game_directory) if self.game_directory else None
        AssetLibraryDialog(self, suggested_root=suggested).exec()

    def show_mod_packaging(self):
        suggested = str(self.game_directory) if self.game_directory else None
        ModPackagingDialog(self, suggested_folder=suggested).exec()

    def show_mod_catalog(self):
        ModCatalogDialog(self).exec()

    def show_creator_toolkit(self):
        CreatorToolkitDialog(workspace=self.game_directory, parent=self).exec()

    def show_mission_creation_suite(self):
        suggested = str(self.game_directory / "designs") if self.game_directory else None
        MissionCreationSuiteDialog(self, suggested_folder=suggested).exec()

    # ---------- Drag/drop, help ----------
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        urls = event.mimeData().urls()
        if not urls:
            return
        path = Path(urls[0].toLocalFile())
        if path.is_dir():
            self._set_workspace(str(path))
        elif path.is_file():
            self._inspect_path(path)
        event.acceptProposedAction()

    def show_shortcuts(self):
        QMessageBox.information(
            self, "Keyboard shortcuts",
            "Ctrl+O   Open workspace folder\n"
            "Ctrl+I    Inspect a file\n"
            "Ctrl+B   Batch scan workspace\n"
            "Ctrl+D   Find duplicate files\n"
            "Ctrl+E   Export latest report\n"
            "Alt+F4   Exit\n\n"
            "Tip: You can also drag a file or folder onto the application window."
        )

    def show_about(self):
        QMessageBox.about(
            self, "About IGI Community Studio",
            f"IGI Community Studio {APP_VERSION} — Community Workbench\n\n"
            "Independent open-source community software. Not affiliated with the owners of Project IGI 2.\n"
            "This release provides general-purpose file research tools; it is not a QVM decompiler."
        )
