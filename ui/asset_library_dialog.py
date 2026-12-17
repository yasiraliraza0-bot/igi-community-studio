"""GUI for reusable tagged asset libraries and collections."""
from pathlib import Path
from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QListWidget,
    QListWidgetItem, QFileDialog, QMessageBox, QLineEdit, QComboBox, QInputDialog,
    QTextEdit, QSplitter
)
from modules.asset_catalog import scan_assets
from modules.asset_library import (
    create_library, import_catalog, set_tags, set_notes, create_collection,
    add_to_collection, search_assets, save_library, load_library, export_library_csv
)


class AssetLibraryDialog(QDialog):
    def __init__(self, parent=None, suggested_root=None):
        super().__init__(parent)
        self.setWindowTitle("Asset Library & Collections")
        self.resize(1050, 700)
        self.root_hint = Path(suggested_root or Path.home())
        self.library = None
        self.visible_assets = []
        root = QVBoxLayout(self)
        heading = QLabel("ASSET LIBRARY & COLLECTIONS")
        heading.setObjectName("SectionTitle")
        root.addWidget(heading)
        intro = QLabel("Build a reusable local catalog, tag resources, add notes and group assets into named collections.")
        intro.setWordWrap(True)
        root.addWidget(intro)
        actions = QHBoxLayout()
        for label, callback in (
            ("New / Scan Folder…", self.new_scan),
            ("Open Library…", self.open_library),
            ("Save Library…", self.save),
            ("Export CSV…", self.export_csv),
            ("New Collection…", self.new_collection),
            ("Add to Collection…", self.add_collection),
        ):
            button = QPushButton(label)
            button.clicked.connect(callback)
            actions.addWidget(button)
        root.addLayout(actions)
        filters = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search file paths and notes…")
        self.search.textChanged.connect(self.refresh_list)
        self.category = QComboBox()
        self.category.addItems(["all", "image", "texture", "audio", "model"])
        self.category.currentTextChanged.connect(self.refresh_list)
        self.tag_filter = QLineEdit()
        self.tag_filter.setPlaceholderText("Filter by exact tag…")
        self.tag_filter.textChanged.connect(self.refresh_list)
        filters.addWidget(self.search, 2)
        filters.addWidget(self.category)
        filters.addWidget(self.tag_filter, 1)
        root.addLayout(filters)
        splitter = QSplitter()
        left_box = QWidget()
        left = QVBoxLayout(left_box)
        left.addWidget(QLabel("LIBRARY ASSETS"))
        self.asset_list = QListWidget()
        self.asset_list.currentRowChanged.connect(self.show_details)
        left.addWidget(self.asset_list)
        right_box = QWidget()
        right = QVBoxLayout(right_box)
        right.addWidget(QLabel("ASSET DETAILS"))
        self.detail = QLabel("Select an asset to edit its tags and notes.")
        self.detail.setWordWrap(True)
        right.addWidget(self.detail)
        self.tags = QLineEdit()
        self.tags.setPlaceholderText("Tags separated by commas, e.g. environment, desert")
        right.addWidget(self.tags)
        self.notes = QTextEdit()
        self.notes.setPlaceholderText("Private notes about this asset…")
        self.notes.setMaximumHeight(140)
        right.addWidget(self.notes)
        apply_button = QPushButton("Apply Tags & Notes")
        apply_button.clicked.connect(self.apply_details)
        right.addWidget(apply_button)
        right.addStretch(1)
        splitter.addWidget(left_box)
        splitter.addWidget(right_box)
        splitter.setSizes([650, 400])
        root.addWidget(splitter, 1)
        self.collections_label = QLabel("Collections: none")
        self.collections_label.setWordWrap(True)
        root.addWidget(self.collections_label)
        self.status = QLabel("Create a library by scanning an asset folder.")
        self.status.setWordWrap(True)
        root.addWidget(self.status)

    def new_scan(self):
        folder = QFileDialog.getExistingDirectory(self, "Choose asset library folder", str(self.root_hint))
        if not folder:
            return
        try:
            catalog = scan_assets(folder)
            self.library = create_library(folder)
            added = import_catalog(self.library, catalog)
            self.root_hint = Path(folder)
            self.refresh_list()
            self.status.setText(f"Library created • {added} assets catalogued • {catalog['skipped']} skipped")
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Library scan failed", str(exc))

    def open_library(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open asset library", str(self.root_hint), "JSON files (*.json)")
        if not path:
            return
        try:
            self.library = load_library(path)
            self.root_hint = Path(self.library["root"])
            self.refresh_list()
            self.status.setText("Opened library: " + path)
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Could not open library", str(exc))

    def refresh_list(self, *_):
        self.asset_list.clear()
        if self.library is None:
            return
        self.visible_assets = search_assets(self.library, self.search.text(), self.category.currentText(), self.tag_filter.text())
        for asset in self.visible_assets:
            tags = ", ".join(asset.get("tags", []))
            item = QListWidgetItem(f"[{asset['category']}] {asset['path']}   •   {tags}")
            self.asset_list.addItem(item)
        names = [f"{c['name']} ({len(c['assets'])})" for c in self.library["collections"]]
        self.collections_label.setText("Collections: " + (" • ".join(names) if names else "none"))
        self.status.setText(f"{len(self.visible_assets)} shown • {len(self.library['assets'])} total assets")

    def _selected_asset(self):
        index = self.asset_list.currentRow()
        if self.library is None or not 0 <= index < len(self.visible_assets):
            return None
        return self.visible_assets[index]

    def show_details(self, *_):
        asset = self._selected_asset()
        if asset is None:
            self.detail.setText("Select an asset to edit its tags and notes.")
            self.tags.clear()
            self.notes.clear()
            return
        self.detail.setText(f"{asset['path']}\nCategory: {asset['category']}")
        self.tags.setText(", ".join(asset.get("tags", [])))
        self.notes.setPlainText(asset.get("notes", ""))

    def apply_details(self):
        asset = self._selected_asset()
        if asset is None:
            return
        try:
            tags = [x.strip() for x in self.tags.text().split(",")]
            set_tags(self.library, asset["path"], tags)
            set_notes(self.library, asset["path"], self.notes.toPlainText())
            self.refresh_list()
            self.status.setText("Asset metadata updated.")
        except (ValueError, KeyError) as exc:
            QMessageBox.warning(self, "Could not update asset", str(exc))

    def new_collection(self):
        if self.library is None:
            QMessageBox.information(self, "No library", "Scan or open a library first.")
            return
        name, ok = QInputDialog.getText(self, "New collection", "Collection name:")
        if not ok:
            return
        try:
            create_collection(self.library, name)
            self.refresh_list()
        except ValueError as exc:
            QMessageBox.warning(self, "Could not create collection", str(exc))

    def add_collection(self):
        asset = self._selected_asset()
        if asset is None:
            QMessageBox.information(self, "Select an asset", "Select an asset first.")
            return
        names = [c["name"] for c in self.library["collections"]]
        if not names:
            QMessageBox.information(self, "No collections", "Create a collection first.")
            return
        name, ok = QInputDialog.getItem(self, "Add to collection", "Collection:", names, 0, False)
        if ok:
            try:
                add_to_collection(self.library, name, asset["path"])
                self.refresh_list()
            except (ValueError, KeyError) as exc:
                QMessageBox.warning(self, "Could not add asset", str(exc))

    def save(self):
        if self.library is None:
            QMessageBox.information(self, "No library", "Create or open a library first.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Save asset library", str(self.root_hint / "asset_library.json"), "JSON files (*.json)")
        if not path:
            return
        if not path.lower().endswith(".json"):
            path += ".json"
        try:
            self.status.setText("Saved: " + save_library(self.library, path))
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Save failed", str(exc))

    def export_csv(self):
        if self.library is None:
            QMessageBox.information(self, "No library", "Create or open a library first.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export asset library", str(self.root_hint / "asset_library.csv"), "CSV files (*.csv)")
        if not path:
            return
        if not path.lower().endswith(".csv"):
            path += ".csv"
        try:
            self.status.setText("Exported: " + export_library_csv(self.library, path))
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Export failed", str(exc))
