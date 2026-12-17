"""Mod Packaging Studio UI."""
from pathlib import Path
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QTextEdit, QPushButton, QFileDialog, QMessageBox, QFormLayout, QTableWidget,
    QTableWidgetItem, QHeaderView, QAbstractItemView)
from modules.mod_packager import build_manifest, validate_manifest, save_manifest, load_manifest, export_package

class ModPackagingDialog(QDialog):
    def __init__(self, parent=None, suggested_folder=None):
        super().__init__(parent)
        self.setWindowTitle("Mod Packaging Studio")
        self.resize(820, 700)
        self.project = None
        self.manifest = None
        root = QVBoxLayout(self)
        heading = QLabel("MOD PACKAGING STUDIO  /  MANIFEST • DEPENDENCIES • RELEASE")
        heading.setObjectName("SectionTitle")
        root.addWidget(heading)
        intro = QLabel("Build a generic release manifest, verify every listed file and export a ZIP for sharing. This does not compile or patch proprietary IGI formats.")
        intro.setWordWrap(True)
        root.addWidget(intro)
        form = QFormLayout()
        self.folder = QLineEdit(str(suggested_folder or ""))
        browse = QPushButton("Browse…")
        browse.clicked.connect(self._browse)
        folder_row = QHBoxLayout()
        folder_row.addWidget(self.folder, 1)
        folder_row.addWidget(browse)
        holder = QLabel()
        holder.setLayout(folder_row)
        self.title = QLineEdit()
        self.version = QLineEdit("1.0.0")
        self.author = QLineEdit()
        self.target = QLineEdit("Project IGI 2")
        self.description = QTextEdit()
        self.description.setMaximumHeight(80)
        self.dependencies = QTextEdit()
        self.dependencies.setPlaceholderText("One dependency per line: Name | minimum version (optional)")
        self.dependencies.setMaximumHeight(90)
        form.addRow("Project folder", holder)
        form.addRow("Package title", self.title)
        form.addRow("Version", self.version)
        form.addRow("Author", self.author)
        form.addRow("Target", self.target)
        form.addRow("Description", self.description)
        form.addRow("Dependencies", self.dependencies)
        root.addLayout(form)
        buttons = QHBoxLayout()
        for label, callback, primary in [
            ("Build Manifest", self._build, True),
            ("Load Manifest…", self._load, False),
            ("Save Manifest…", self._save, False),
            ("Validate Files", self._validate, False),
            ("Export Release ZIP…", self._export, True),
        ]:
            button = QPushButton(label)
            if primary:
                button.setObjectName("PrimaryButton")
            button.clicked.connect(callback)
            buttons.addWidget(button)
        root.addLayout(buttons)
        self.summary = QLabel("Choose a mod project folder, then build its manifest.")
        self.summary.setWordWrap(True)
        root.addWidget(self.summary)
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Relative path", "Size", "SHA-256"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        root.addWidget(self.table, 1)
        note = QLabel("Only files inside the selected project are packaged. Symlinks and unsafe paths are rejected; original game files are not changed.")
        note.setObjectName("MetricNote")
        note.setWordWrap(True)
        root.addWidget(note)

    def _browse(self):
        folder = QFileDialog.getExistingDirectory(self, "Choose mod project folder", self.folder.text() or str(Path.home()))
        if folder:
            self.folder.setText(folder)

    def _root(self):
        path = Path(self.folder.text()).expanduser()
        if not path.is_dir():
            raise ValueError("Choose an existing project folder.")
        return path.resolve()

    def _dependency_list(self):
        result = []
        for line in self.dependencies.toPlainText().splitlines():
            line = line.strip()
            if not line:
                continue
            parts = [part.strip() for part in line.split("|", 1)]
            result.append({"name": parts[0], "minimum_version": parts[1] if len(parts) > 1 else ""})
        return result

    def _show_manifest(self):
        entries = self.manifest.get("files", [])
        self.table.setRowCount(len(entries))
        for row, item in enumerate(entries):
            self.table.setItem(row, 0, QTableWidgetItem(item["path"]))
            self.table.setItem(row, 1, QTableWidgetItem(f'{item["size"]:,}'))
            self.table.setItem(row, 2, QTableWidgetItem(item["sha256"]))
        self.summary.setText(f'{self.manifest["title"]}  •  v{self.manifest["version"]}  •  {len(entries)} files  •  {len(self.manifest.get("dependencies", []))} dependencies')

    def _build(self):
        try:
            self.manifest = build_manifest(self._root(), self.title.text() or None,
                self.version.text(), self.author.text(), self.description.toPlainText(),
                self.target.text(), self._dependency_list())
            self._show_manifest()
            self.summary.setText(self.summary.text() + "  •  Manifest built")
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Manifest build failed", str(exc))

    def _load(self):
        path, _ = QFileDialog.getOpenFileName(self, "Load package manifest", "", "JSON files (*.json)")
        if not path:
            return
        try:
            self.manifest = load_manifest(path)
            self.title.setText(self.manifest.get("title", ""))
            self.version.setText(self.manifest.get("version", "1.0.0"))
            self.author.setText(self.manifest.get("author", ""))
            self.target.setText(self.manifest.get("target", ""))
            self.description.setPlainText(self.manifest.get("description", ""))
            self.dependencies.setPlainText("\n".join(
                x["name"] + (" | " + x.get("minimum_version", "") if x.get("minimum_version") else "")
                for x in self.manifest.get("dependencies", [])))
            self._show_manifest()
        except (OSError, ValueError, KeyError) as exc:
            QMessageBox.critical(self, "Manifest load failed", str(exc))

    def _save(self):
        if not self.manifest:
            self._build()
        if not self.manifest:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Save package manifest", "package_manifest.json", "JSON files (*.json)")
        if not path:
            return
        if not path.lower().endswith(".json"):
            path += ".json"
        try:
            save_manifest(self.manifest, path)
            self.summary.setText("Manifest saved: " + path)
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Manifest save failed", str(exc))

    def _validate(self):
        if not self.manifest:
            self._build()
        if not self.manifest:
            return
        try:
            report = validate_manifest(self.manifest, self._root())
            message = ("VALID" if report["valid"] else "ISSUES FOUND") + f"\nFiles: {report['file_count']}\nDependencies: {report['dependency_count']}"
            if report["issues"]:
                message += "\n\n" + "\n".join("• " + issue for issue in report["issues"])
            self.summary.setText(message)
            QMessageBox.information(self, "Package validation", message)
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Validation failed", str(exc))

    def _export(self):
        if not self.manifest:
            self._build()
        if not self.manifest:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export release ZIP", self.manifest["title"] + "-" + self.manifest["version"] + ".zip", "ZIP files (*.zip)")
        if not path:
            return
        if not path.lower().endswith(".zip"):
            path += ".zip"
        try:
            result = export_package(self._root(), path, self.manifest)
            message = f'Release package created.\nFiles: {result["files"]}\nSize: {result["size"]:,} bytes\n{result["path"]}'
            self.summary.setText(message)
            QMessageBox.information(self, "Export complete", message)
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Export failed", str(exc))
