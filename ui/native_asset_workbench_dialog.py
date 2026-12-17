"""Native IGI 2 model asset workbench backed by IGI2Conv."""
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QFileDialog, QTreeWidget, QTreeWidgetItem, QPlainTextEdit, QMessageBox,
    QSplitter, QHeaderView, QAbstractItemView, QWidget, QTabWidget, QScrollArea
)

from modules.igi2_converter_bridge import find_igi2conv, export_mef, is_environment_model
from modules.mission_library import DEFAULT_GAME_ROOT
from modules.terrain_inspector import scan_terrain_files, inspect_terrain_file, decode_tlm


class NativeAssetWorkbenchDialog(QDialog):
    MAX_MODELS = 5000

    def __init__(self, game_root=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("IGI Community Studio — Native Asset Workbench")
        self.resize(1180, 760)
        self.game_root = Path(game_root) if game_root else DEFAULT_GAME_ROOT
        self.converter_path = find_igi2conv(self.game_root)
        self.models = []
        self._build_ui()
        if self.game_root and self.game_root.is_dir():
            self.scan_models()

    def _build_ui(self):
        root = QVBoxLayout(self)
        heading = QLabel("ENVIRONMENT ASSETS  /  MEF → OBJ")
        heading.setObjectName("PageTitle")
        root.addWidget(heading)

        converter_row = QHBoxLayout()
        converter_row.addWidget(QLabel("IGI2Conv"))
        self.converter_edit = QLineEdit(str(self.converter_path or ""))
        self.converter_edit.setPlaceholderText("Select igi2conv.exe from the IGI2Conv release package")
        converter_row.addWidget(self.converter_edit, 1)
        browse_converter = QPushButton("BROWSE…")
        browse_converter.clicked.connect(self.choose_converter)
        converter_row.addWidget(browse_converter)
        root.addLayout(converter_row)

        path_row = QHBoxLayout()
        self.root_label = QLabel(str(self.game_root or "No game folder selected"))
        self.root_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        path_row.addWidget(self.root_label, 1)
        choose_root = QPushButton("SELECT GAME FOLDER…")
        choose_root.clicked.connect(self.choose_game_root)
        path_row.addWidget(choose_root)
        scan = QPushButton("SCAN MODELS")
        scan.clicked.connect(self.scan_models)
        path_row.addWidget(scan)
        terrain = QPushButton("INSPECT TERRAIN DATA")
        terrain.clicked.connect(self.open_terrain_inspector)
        path_row.addWidget(terrain)
        root.addLayout(path_row)

        split = QSplitter(Qt.Orientation.Vertical)
        self.table = QTreeWidget()
        self.table.setHeaderLabels(["Model file", "Relative folder", "Size"])
        self.table.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.header().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.header().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.table.itemSelectionChanged.connect(self.show_selection)
        self.table.itemDoubleClicked.connect(lambda *_: self.export_selected())
        split.addWidget(self.table)

        lower = QVBoxLayout()
        output_row = QHBoxLayout()
        output_row.addWidget(QLabel("Export folder"))
        default_output = (self.game_root.parent / "IGI_Community_Exports") if self.game_root else Path.home() / "IGI_Community_Exports"
        self.output_edit = QLineEdit(str(default_output))
        output_row.addWidget(self.output_edit, 1)
        choose_output = QPushButton("BROWSE…")
        choose_output.clicked.connect(self.choose_output)
        output_row.addWidget(choose_output)
        lower.addLayout(output_row)

        buttons = QHBoxLayout()
        self.export_button = QPushButton("EXPORT SELECTED MEF → OBJ")
        self.export_button.clicked.connect(self.export_selected)
        self.export_button.setEnabled(False)
        buttons.addWidget(self.export_button)
        buttons.addStretch(1)
        lower_widget = self._log_widget()
        lower.addWidget(lower_widget, 1)
        lower_host = QWidget()
        lower_host.setLayout(lower)
        split.addWidget(lower_host)
        split.setSizes([430, 260])
        root.addWidget(split, 1)
        self.status = QLabel("Read-only source access • Converted OBJ files go to a separate export folder")
        root.addWidget(self.status)

    def _log_widget(self):
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setPlaceholderText("Export results and converter diagnostics appear here.")
        return self.log

    def choose_converter(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select IGI2Conv executable", "", "IGI2Conv (igi2conv.exe);;All files (*)")
        if path:
            self.converter_edit.setText(path)

    def choose_game_root(self):
        path = QFileDialog.getExistingDirectory(self, "Select IGI 2 installation", str(self.game_root or Path.home()))
        if path:
            self.game_root = Path(path)
            self.root_label.setText(path)
            detected = find_igi2conv(self.game_root)
            if detected and not self.converter_edit.text().strip():
                self.converter_edit.setText(str(detected))
            self.scan_models()

    def choose_output(self):
        path = QFileDialog.getExistingDirectory(self, "Choose separate export folder", self.output_edit.text())
        if path:
            self.output_edit.setText(path)

    def scan_models(self):
        if not self.game_root or not self.game_root.is_dir():
            QMessageBox.information(self, "Select game folder", "Select the installed IGI 2 folder first.")
            return
        self.models = []
        for path in self.game_root.rglob("*"):
            if path.is_file() and path.suffix.casefold() in {".mef", ".mex"} and is_environment_model(path):
                try:
                    size = path.stat().st_size
                except OSError:
                    continue
                self.models.append((path, size))
                if len(self.models) >= self.MAX_MODELS:
                    break
        self.models.sort(key=lambda item: str(item[0]).casefold())
        self.table.clear()
        for path, size in self.models:
            item = QTreeWidgetItem([path.name, str(path.parent.relative_to(self.game_root)), f"{size:,} bytes"])
            item.setData(0, Qt.ItemDataRole.UserRole, str(path))
            self.table.addTopLevelItem(item)
        suffix = " (limit reached)" if len(self.models) >= self.MAX_MODELS else ""
        self.status.setText(f"Found {len(self.models)} environment model files{suffix} • Source files were not modified")
        self.log.appendPlainText(f"Scanned: {self.game_root} — {len(self.models)} environment MEF/MEX files{suffix}")

    def show_selection(self):
        count = len(self.table.selectedItems())
        self.export_button.setEnabled(count > 0)
        self.status.setText(f"{count} model(s) selected • Source files remain read-only")

    def open_terrain_inspector(self):
        if not self.game_root or not self.game_root.is_dir():
            QMessageBox.information(self, "Select game folder", "Select the installed IGI 2 folder first.")
            return
        TerrainDataInspectorDialog(self.game_root, self).exec()

    def export_selected(self):
        selected = self.table.selectedItems()
        if not selected:
            return
        executable = Path(self.converter_edit.text().strip()) if self.converter_edit.text().strip() else None
        if not executable or not executable.is_file():
            QMessageBox.warning(self, "IGI2Conv not found", "Select the IGI2Conv executable from its official release package first.")
            return
        output_text = self.output_edit.text().strip()
        if not output_text:
            QMessageBox.warning(self, "Choose export folder", "Choose a separate export folder.")
            return
        output_root = Path(output_text).expanduser().resolve()
        if output_root == self.game_root.resolve() or self.game_root.resolve() in output_root.parents:
            QMessageBox.warning(self, "Choose a separate folder", "Exports must be outside the installed game folder.")
            return
        completed = 0
        failures = 0
        for item in selected:
            source = Path(item.data(0, Qt.ItemDataRole.UserRole))
            relative = source.relative_to(self.game_root)
            destination = (output_root / relative).with_suffix(".obj")
            try:
                result = export_mef(executable, source, destination)
                self.log.appendPlainText(f"EXPORTED  {source.name} → {result['output']} ({result['size']:,} bytes)")
                completed += 1
            except Exception as exc:
                self.log.appendPlainText(f"FAILED    {source}: {exc}")
                failures += 1
        self.status.setText(f"Export complete • {completed} succeeded • {failures} failed • Originals untouched")
        if failures:
            QMessageBox.warning(self, "Export completed with errors", f"Exported: {completed}\nFailed: {failures}\n\nSee the log for details.")
        else:
            QMessageBox.information(self, "Export complete", f"Exported {completed} model(s) to:\n{output_root}\n\nOriginal game files were not modified.")


class TerrainDataInspectorDialog(QDialog):
    """Read-only terrain inventory with validated TLM lightmap preview."""
    def __init__(self, game_root, parent=None):
        super().__init__(parent)
        self.game_root = Path(game_root)
        self._tlm_image = None
        self.setWindowTitle("IGI Community Studio — Terrain Data Inspector")
        self.resize(1180, 760)
        layout = QVBoxLayout(self)
        title = QLabel("TERRAIN DATA  /  THM · TMM · TLM · OLM")
        title.setObjectName("PageTitle")
        layout.addWidget(title)
        note = QLabel(
            "TLM files have a validated BGRA lightmap preview. THM, TMM and OLM "
            "remain raw-only until their layouts are verified against real samples."
        )
        note.setWordWrap(True)
        layout.addWidget(note)
        split = QSplitter(Qt.Orientation.Horizontal)
        self.files = QTreeWidget()
        self.files.setHeaderLabels(["File", "Type", "Size"])
        self.files.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.files.header().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.files.header().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.files.itemSelectionChanged.connect(self.inspect_selected)
        split.addWidget(self.files)
        self.details = QTabWidget()
        self.summary = QPlainTextEdit()
        self.summary.setReadOnly(True)
        self.hex_view = QPlainTextEdit()
        self.hex_view.setReadOnly(True)
        self.hex_view.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.details.addTab(self.summary, "File facts")
        self.details.addTab(self.hex_view, "Hex preview")
        preview_page = QWidget()
        preview_layout = QVBoxLayout(preview_page)
        self.preview_label = QLabel("Select a .tlm file to preview its lightmap.")
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setMinimumSize(280, 220)
        self.preview_scroll = QScrollArea()
        self.preview_scroll.setWidgetResizable(False)
        self.preview_scroll.setWidget(self.preview_label)
        preview_layout.addWidget(self.preview_scroll, 1)
        self.export_png_button = QPushButton("EXPORT LIGHTMAP PREVIEW AS PNG…")
        self.export_png_button.setEnabled(False)
        self.export_png_button.clicked.connect(self.export_tlm_png)
        preview_layout.addWidget(self.export_png_button)
        self.details.addTab(preview_page, "TLM lightmap")
        split.addWidget(self.details)
        split.setSizes([420, 760])
        layout.addWidget(split, 1)
        self.status = QLabel("Scanning terrain-related data files…")
        layout.addWidget(self.status)
        self.refresh()

    def refresh(self):
        self.files.clear()
        try:
            rows = scan_terrain_files(self.game_root)
        except (OSError, ValueError) as exc:
            self.status.setText(f"Scan failed: {exc}")
            return
        for path, size in rows:
            item = QTreeWidgetItem([path.name, path.suffix.upper(), f"{size:,} bytes"])
            item.setData(0, Qt.ItemDataRole.UserRole, str(path))
            self.files.addTopLevelItem(item)
        self.status.setText(
            f"{len(rows)} terrain/lightmap data file(s) found • "
            "No source files modified • Inventory cap: 5,000"
        )

    def inspect_selected(self):
        item = self.files.currentItem()
        if item is None:
            return
        path = Path(item.data(0, Qt.ItemDataRole.UserRole))
        self._tlm_image = None
        self.export_png_button.setEnabled(False)
        self.preview_label.clear()
        self.preview_label.setText("No decoded image preview is available for this format.")
        try:
            info = inspect_terrain_file(path)
        except (OSError, ValueError) as exc:
            self.summary.setPlainText(f"Inspection failed: {exc}")
            self.hex_view.clear()
            return
        format_note = (
            "FORMAT STATUS: Raw inspection only; no verified decoder is available for this extension."
        )
        if path.suffix.casefold() == ".tlm":
            try:
                decoded = decode_tlm(path)
                image = QImage(
                    decoded["pixels"], decoded["width"], decoded["height"],
                    decoded["width"] * 4, QImage.Format.Format_ARGB32
                ).copy()
                if image.isNull():
                    raise ValueError("Qt could not create an image from the validated pixel buffer.")
                self._tlm_image = image
                self.preview_label.setPixmap(QPixmap.fromImage(image))
                self.preview_label.resize(image.size())
                self.export_png_button.setEnabled(True)
                format_note = (
                    "FORMAT STATUS: Header and exact payload length validated; "
                    "BGRA8888 lightmap decoded for preview. This is a lightmap, not terrain elevation."
                )
                self.details.setCurrentIndex(2)
            except (OSError, ValueError) as exc:
                format_note = f"TLM DECODE FAILED: {exc}"
                self.preview_label.setText("TLM could not be decoded safely.")
        self.summary.setPlainText(
            f"FILE: {info['name']}\nPATH: {info['path']}\n"
            f"TYPE: {info['extension'].upper()}\nSIZE: {info['size']:,} bytes\n"
            f"SHA-256: {info['sha256']}\nHEADER (first 32 bytes): {info['header_hex'] or '(empty)'}\n"
            f"PREVIEW: {info['preview_bytes']} bytes\n\n{format_note}"
        )
        self.hex_view.setPlainText(info["hex_dump"])
        self.status.setText(f"Inspected {info['name']} • Read-only")

    def export_tlm_png(self):
        if self._tlm_image is None:
            return
        current = self.files.currentItem()
        name = Path(current.data(0, Qt.ItemDataRole.UserRole)).stem if current else "terrain_lightmap"
        filename, _ = QFileDialog.getSaveFileName(
            self, "Export decoded lightmap preview", f"{name}.png", "PNG image (*.png)"
        )
        if not filename:
            return
        if not filename.casefold().endswith(".png"):
            filename += ".png"
        if not self._tlm_image.save(filename, "PNG"):
            QMessageBox.critical(self, "PNG export failed", "Qt could not write the PNG file.")
            return
        self.status.setText(f"Decoded TLM preview exported: {filename}")
