"""GUI for linking campaign missions to locally catalogued assets."""
from pathlib import Path
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QListWidget,
    QListWidgetItem, QFileDialog, QMessageBox, QSplitter
)
from modules.mission_designer import load_design
from modules.asset_catalog import scan_assets
from modules.mission_asset_workspace import (
    new_workspace, assign_asset, remove_asset, save_workspace, load_workspace,
    export_workspace_markdown
)


class MissionAssetWorkspaceDialog(QDialog):
    def __init__(self, parent=None, suggested_root=None):
        super().__init__(parent)
        self.setWindowTitle("Mission Asset Workspace")
        self.resize(980, 650)
        self.suggested_root = Path(suggested_root or Path.home())
        self.data = None
        self.assets = []
        root = QVBoxLayout(self)
        heading = QLabel("MISSION ASSET WORKSPACE")
        heading.setObjectName("SectionTitle")
        root.addWidget(heading)
        intro = QLabel(
            "Load a campaign design, scan a local asset folder, then assign asset references to each mission. "
            "Only relative paths are stored; source assets are never changed."
        )
        intro.setWordWrap(True)
        root.addWidget(intro)
        actions = QHBoxLayout()
        for label, callback in (
            ("Load Campaign JSON…", self.load_design_file),
            ("Scan Asset Folder…", self.scan_folder),
            ("Open Workspace…", self.open_workspace),
            ("Save Workspace…", self.save),
            ("Export Plan…", self.export),
        ):
            button = QPushButton(label)
            button.clicked.connect(callback)
            actions.addWidget(button)
        root.addLayout(actions)
        splitter = QSplitter()
        left = QVBoxLayout()
        left_box = __import__("PySide6.QtWidgets", fromlist=["QWidget"]).QWidget()
        left_box.setLayout(left)
        left.addWidget(QLabel("MISSIONS"))
        self.missions = QListWidget()
        self.missions.currentRowChanged.connect(self.refresh_assignments)
        left.addWidget(self.missions)
        right = QVBoxLayout()
        right_box = __import__("PySide6.QtWidgets", fromlist=["QWidget"]).QWidget()
        right_box.setLayout(right)
        right.addWidget(QLabel("AVAILABLE ASSETS"))
        self.asset_list = QListWidget()
        right.addWidget(self.asset_list)
        add_button = QPushButton("Assign selected asset →")
        add_button.clicked.connect(self.assign_selected)
        right.addWidget(add_button)
        right.addWidget(QLabel("ASSIGNED TO SELECTED MISSION"))
        self.assigned = QListWidget()
        right.addWidget(self.assigned)
        remove_button = QPushButton("Remove assignment")
        remove_button.clicked.connect(self.remove_selected)
        right.addWidget(remove_button)
        splitter.addWidget(left_box)
        splitter.addWidget(right_box)
        splitter.setSizes([320, 620])
        root.addWidget(splitter, 1)
        self.status = QLabel("Load a campaign JSON file to begin.")
        self.status.setWordWrap(True)
        root.addWidget(self.status)
        note = QLabel("This tool organizes references only. It does not decode proprietary formats or build playable mission files.")
        note.setObjectName("MetricNote")
        note.setWordWrap(True)
        root.addWidget(note)

    def load_design_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Load campaign design", str(self.suggested_root), "JSON files (*.json)")
        if not path:
            return
        try:
            design = load_design(path)
            root = self.suggested_root if self.suggested_root.is_dir() else Path.home()
            self.data = new_workspace(path, root, design)
            self.missions.clear()
            for mission in self.data["missions"]:
                self.missions.addItem(mission["name"])
            self.status.setText(f"Loaded {len(self.data['missions'])} missions. Now scan the asset folder.")
            self.refresh_assignments()
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Could not load campaign", str(exc))

    def scan_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Choose asset folder", str(self.suggested_root))
        if not folder:
            return
        try:
            result = scan_assets(folder)
            self.assets = result["assets"]
            self.asset_list.clear()
            for asset in self.assets:
                item = QListWidgetItem(f"[{asset['category']}] {asset['relative_path']}  •  {asset['size']:,} bytes")
                item.setData(256, asset)
                self.asset_list.addItem(item)
            self.suggested_root = Path(folder)
            if self.data is not None:
                self.data["asset_root"] = result["root"]
            self.status.setText(f"Catalogued {result['count']} assets • skipped {result['skipped']} • root: {result['root']}")
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Asset scan failed", str(exc))

    def refresh_assignments(self, *_):
        self.assigned.clear()
        if self.data is None:
            return
        index = self.missions.currentRow()
        if not 0 <= index < len(self.data["missions"]):
            return
        for asset in self.data["missions"][index]["assets"]:
            item = QListWidgetItem(f"[{asset.get('category', 'unknown')}] {asset['path']}")
            self.assigned.addItem(item)
        self.status.setText(
            f"{self.data['design_title']} • {len(self.data['missions'])} missions • "
            f"{sum(len(m['assets']) for m in self.data['missions'])} assignments"
        )

    def assign_selected(self):
        if self.data is None or self.missions.currentRow() < 0:
            QMessageBox.information(self, "Select a mission", "Load a campaign and select a mission first.")
            return
        item = self.asset_list.currentItem()
        if item is None:
            QMessageBox.information(self, "Select an asset", "Choose an asset from the available assets list.")
            return
        asset = item.data(256)
        try:
            assign_asset(self.data, self.missions.currentRow(), asset["path"], asset["category"])
            self.refresh_assignments()
        except (OSError, ValueError, IndexError) as exc:
            QMessageBox.warning(self, "Assignment failed", str(exc))

    def remove_selected(self):
        if self.data is None or self.missions.currentRow() < 0 or self.assigned.currentRow() < 0:
            return
        try:
            remove_asset(self.data, self.missions.currentRow(), self.assigned.currentRow())
            self.refresh_assignments()
        except (ValueError, IndexError) as exc:
            QMessageBox.warning(self, "Could not remove assignment", str(exc))

    def open_workspace(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open mission-asset workspace", str(self.suggested_root), "JSON files (*.json)")
        if not path:
            return
        try:
            self.data = load_workspace(path)
            self.missions.clear()
            for mission in self.data["missions"]:
                self.missions.addItem(mission["name"])
            root = Path(self.data["asset_root"])
            if root.is_dir():
                self.scan_existing_root(root)
            self.refresh_assignments()
            self.status.setText("Opened workspace: " + path)
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Could not open workspace", str(exc))

    def scan_existing_root(self, root):
        result = scan_assets(root)
        self.assets = result["assets"]
        self.asset_list.clear()
        for asset in self.assets:
            item = QListWidgetItem(f"[{asset['category']}] {asset['relative_path']}  •  {asset['size']:,} bytes")
            item.setData(256, asset)
            self.asset_list.addItem(item)

    def save(self):
        if self.data is None:
            QMessageBox.information(self, "Nothing to save", "Load a campaign design first.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Save mission-asset workspace", str(self.suggested_root / "mission_assets.json"), "JSON files (*.json)")
        if not path:
            return
        if not path.lower().endswith(".json"):
            path += ".json"
        try:
            self.status.setText("Saved: " + save_workspace(self.data, path))
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Save failed", str(exc))

    def export(self):
        if self.data is None:
            QMessageBox.information(self, "Nothing to export", "Load a campaign design first.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export mission asset plan", str(self.suggested_root / "mission_asset_plan.md"), "Markdown files (*.md)")
        if not path:
            return
        if not path.lower().endswith(".md"):
            path += ".md"
        try:
            self.status.setText("Exported: " + export_workspace_markdown(self.data, path))
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Export failed", str(exc))
