"""GUI for the local Community Mod Hub."""
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QPushButton,
    QLineEdit, QTextEdit, QComboBox, QCheckBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QFileDialog, QMessageBox, QAbstractItemView, QDialogButtonBox
)

from modules.mod_catalog import (
    new_catalog, build_profile, add_profile, update_profile, remove_profile,
    search_profiles, save_catalog, load_catalog, import_catalog, export_catalog_csv,
    CATEGORIES, STATUSES
)


class ModProfileDialog(QDialog):
    def __init__(self, parent=None, profile=None):
        super().__init__(parent)
        self.setWindowTitle("Mod Profile")
        self.resize(520, 620)
        profile = profile or {}
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.name = QLineEdit(profile.get("name", ""))
        self.version = QLineEdit(profile.get("version", "1.0"))
        self.author = QLineEdit(profile.get("author", ""))
        self.target = QLineEdit(profile.get("target", "Project IGI 2"))
        self.category = QComboBox()
        self.category.addItems(sorted(CATEGORIES))
        self.category.setCurrentText(profile.get("category", "Other"))
        self.status = QComboBox()
        self.status.addItems(sorted(STATUSES))
        self.status.setCurrentText(profile.get("status", "Planned"))
        self.tags = QLineEdit(", ".join(profile.get("tags", [])))
        self.homepage = QLineEdit(profile.get("homepage", ""))
        self.project_path = QLineEdit(profile.get("project_path", ""))
        path_row = QHBoxLayout()
        path_row.addWidget(self.project_path, 1)
        browse = QPushButton("Browse…")
        browse.clicked.connect(self._browse)
        path_row.addWidget(browse)
        self.description = QTextEdit()
        self.description.setPlainText(profile.get("description", ""))
        self.description.setMaximumHeight(110)
        self.favorite = QCheckBox("Mark as favorite")
        self.favorite.setChecked(bool(profile.get("favorite", False)))
        form.addRow("Mod name *", self.name)
        form.addRow("Version", self.version)
        form.addRow("Author", self.author)
        form.addRow("Target", self.target)
        form.addRow("Category", self.category)
        form.addRow("Status", self.status)
        form.addRow("Tags (comma-separated)", self.tags)
        form.addRow("Homepage URL", self.homepage)
        form.addRow("Local project folder", path_row)
        form.addRow("Description", self.description)
        form.addRow("", self.favorite)
        layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _browse(self):
        folder = QFileDialog.getExistingDirectory(self, "Choose local mod project folder")
        if folder:
            self.project_path.setText(folder)

    def profile(self):
        return build_profile(
            self.name.text(), self.version.text(), self.author.text(), self.target.text(),
            self.category.currentText(), self.description.toPlainText(),
            [x.strip() for x in self.tags.text().split(",") if x.strip()],
            self.homepage.text(), self.project_path.text(), self.status.currentText(),
            self.favorite.isChecked()
        )


class ModCatalogDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Community Mod Hub — Local Catalog")
        self.resize(1120, 720)
        self.catalog = new_catalog()
        self.current_path = None
        root = QVBoxLayout(self)
        intro = QLabel("LOCAL MOD DIRECTORY  •  Search, organize and track community mod projects")
        intro.setObjectName("SectionTitle")
        intro.setWordWrap(True)
        root.addWidget(intro)

        filters = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search name, author, description or tags…")
        self.search.textChanged.connect(self.refresh)
        self.category = QComboBox()
        self.category.addItems(["All"] + sorted(CATEGORIES))
        self.category.currentTextChanged.connect(self.refresh)
        self.status = QComboBox()
        self.status.addItems(["All"] + sorted(STATUSES))
        self.status.currentTextChanged.connect(self.refresh)
        self.favorites = QCheckBox("Favorites only")
        self.favorites.stateChanged.connect(self.refresh)
        filters.addWidget(self.search, 1)
        filters.addWidget(self.category)
        filters.addWidget(self.status)
        filters.addWidget(self.favorites)
        root.addLayout(filters)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["Mod", "Version", "Author", "Category", "Status", "★"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for col in range(1, 6):
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.itemSelectionChanged.connect(self.show_details)
        root.addWidget(self.table, 1)

        self.details = QTextEdit()
        self.details.setReadOnly(True)
        self.details.setMaximumHeight(125)
        self.details.setPlaceholderText("Select a mod profile to view its details.")
        root.addWidget(self.details)

        actions = QHBoxLayout()
        for label, callback in [
            ("＋ Add Profile", self.add_mod), ("Edit", self.edit_mod),
            ("Remove", self.remove_mod), ("Open Project Folder", self.open_project),
            ("Open Homepage", self.open_homepage), ("Import JSON…", self.import_json),
            ("Save JSON…", self.save_json), ("Export CSV…", self.export_csv)
        ]:
            button = QPushButton(label)
            button.clicked.connect(callback)
            actions.addWidget(button)
        root.addLayout(actions)
        self.count = QLabel("0 mod profiles")
        self.count.setObjectName("MetricNote")
        root.addWidget(self.count)
        self.refresh()

    def _selected_index(self):
        row = self.table.currentRow()
        if row < 0:
            return None
        item = self.table.item(row, 0)
        return int(item.data(Qt.ItemDataRole.UserRole)) if item else None

    def refresh(self, *_):
        try:
            rows = search_profiles(self.catalog, self.search.text(), self.category.currentText(),
                                   self.status.currentText(), self.favorites.isChecked())
        except ValueError as exc:
            QMessageBox.warning(self, "Catalog issue", str(exc))
            return
        self.table.setRowCount(len(rows))
        for row, item in enumerate(rows):
            values = [item["name"], item["version"], item["author"], item["category"],
                      item["status"], "Yes" if item["favorite"] else ""]
            for col, value in enumerate(values):
                cell = QTableWidgetItem(str(value))
                if col == 0:
                    cell.setData(Qt.ItemDataRole.UserRole, item["index"])
                self.table.setItem(row, col, cell)
        self.count.setText(f"{len(rows)} shown  •  {len(self.catalog['mods'])} total profiles")

    def show_details(self):
        index = self._selected_index()
        if index is None or index >= len(self.catalog["mods"]):
            self.details.clear()
            return
        p = self.catalog["mods"][index]
        self.details.setPlainText(
            f"{p['name']}  •  {p['version']}\n"
            f"Author: {p['author']}   Target: {p['target']}\n"
            f"Tags: {', '.join(p['tags']) or 'None'}\n"
            f"{p['description']}\n"
            f"Homepage: {p['homepage'] or 'Not provided'}\n"
            f"Project folder: {p['project_path'] or 'Not linked'}"
        )

    def add_mod(self):
        dialog = ModProfileDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                self.catalog = add_profile(self.catalog, dialog.profile())
                self.refresh()
            except (ValueError, TypeError) as exc:
                QMessageBox.warning(self, "Cannot add profile", str(exc))

    def edit_mod(self):
        index = self._selected_index()
        if index is None:
            QMessageBox.information(self, "Select a mod", "Select a profile first.")
            return
        dialog = ModProfileDialog(self, self.catalog["mods"][index])
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                self.catalog = update_profile(self.catalog, index, dialog.profile())
                self.refresh()
            except (ValueError, TypeError) as exc:
                QMessageBox.warning(self, "Cannot update profile", str(exc))

    def remove_mod(self):
        index = self._selected_index()
        if index is None:
            return
        answer = QMessageBox.question(self, "Remove profile", "Remove this catalog entry? Source files will not be touched.")
        if answer == QMessageBox.StandardButton.Yes:
            self.catalog = remove_profile(self.catalog, index)
            self.details.clear()
            self.refresh()

    def open_project(self):
        index = self._selected_index()
        if index is None:
            return
        path = Path(self.catalog["mods"][index]["project_path"])
        if path.is_dir():
            from PySide6.QtGui import QDesktopServices
            from PySide6.QtCore import QUrl
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))
        else:
            QMessageBox.information(self, "Folder unavailable", "This profile has no valid local project folder.")

    def open_homepage(self):
        index = self._selected_index()
        if index is None:
            return
        url = self.catalog["mods"][index]["homepage"]
        if url:
            from PySide6.QtGui import QDesktopServices
            from PySide6.QtCore import QUrl
            QDesktopServices.openUrl(QUrl(url))
        else:
            QMessageBox.information(self, "No homepage", "This profile has no homepage URL.")

    def import_json(self):
        path, _ = QFileDialog.getOpenFileName(self, "Import mod catalog", "", "JSON files (*.json)")
        if not path:
            return
        try:
            incoming = load_catalog(path)
            self.catalog, added, skipped = import_catalog(self.catalog, incoming)
            self.current_path = None
            self.refresh()
            QMessageBox.information(self, "Import complete", f"Imported: {added}\nSkipped duplicates: {skipped}")
        except (OSError, ValueError, TypeError) as exc:
            QMessageBox.critical(self, "Import failed", str(exc))

    def save_json(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save mod catalog", "igi_mod_catalog.json", "JSON files (*.json)")
        if not path:
            return
        if not path.lower().endswith(".json"):
            path += ".json"
        try:
            save_catalog(self.catalog, path)
            self.current_path = path
            QMessageBox.information(self, "Catalog saved", f"Saved {len(self.catalog['mods'])} profiles.")
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Save failed", str(exc))

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export mod catalog", "igi_mod_catalog.csv", "CSV files (*.csv)")
        if not path:
            return
        if not path.lower().endswith(".csv"):
            path += ".csv"
        try:
            export_catalog_csv(self.catalog, path)
            QMessageBox.information(self, "Export complete", "Catalog exported to CSV.")
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Export failed", str(exc))
