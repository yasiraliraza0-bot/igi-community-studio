"""IGI 2 mission folder browser (read-only inventory)."""
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFileDialog,
    QTableWidget, QTableWidgetItem, QHeaderView, QPlainTextEdit, QSplitter,
    QMessageBox, QWidget
)

from modules.mission_library import DEFAULT_GAME_ROOT, discover_missions
from ui.qsc_source_viewer_dialog import QscSourceViewerDialog


class MissionBrowserDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("IGI Community Studio — Mission Library")
        self.resize(1120, 720)
        self.root_path = DEFAULT_GAME_ROOT
        self.missions = []
        self._build_ui()
        self.path_label.setText(str(self.root_path))
        if self.root_path.is_dir():
            self.refresh()
        else:
            self.details.setPlainText(
                "DEFAULT GAME LOCATION\n"
                f"{self.root_path}\n\n"
                "This location is configured for automatic scanning. "
                "If the game is installed elsewhere on this PC, use SELECT GAME / MISSIONS FOLDER."
            )

    def _build_ui(self):
        layout = QVBoxLayout(self)
        header = QHBoxLayout()
        title = QLabel("INSTALLED MISSION LIBRARY")
        title.setObjectName("PageTitle")
        header.addWidget(title)
        header.addStretch(1)
        self.path_label = QLabel("No game folder selected")
        self.path_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        header.addWidget(self.path_label, 1)
        choose = QPushButton("SELECT GAME / MISSIONS FOLDER")
        choose.clicked.connect(self.choose_folder)
        header.addWidget(choose)
        refresh = QPushButton("REFRESH")
        refresh.clicked.connect(self.refresh)
        header.addWidget(refresh)
        layout.addLayout(header)

        split = QSplitter(Qt.Orientation.Horizontal)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Mission folder", "Group", "Source", "Compiled"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.itemSelectionChanged.connect(self.show_selected)
        split.addWidget(self.table)

        right = QVBoxLayout()
        panel = QLabel("MISSION FILE INVENTORY")
        panel.setObjectName("PanelHeader")
        right.addWidget(panel)
        self.details = QPlainTextEdit()
        self.details.setReadOnly(True)
        self.details.setPlaceholderText("Select a mission to inspect its folder and available level files.")
        right.addWidget(self.details, 1)
        self.open_source_button = QPushButton("OPEN READABLE QSC SOURCE")
        self.open_source_button.setEnabled(False)
        self.open_source_button.clicked.connect(self.open_source)
        right.addWidget(self.open_source_button)
        right_widget = QWidget()
        right_widget.setLayout(right)
        split.addWidget(right_widget)
        split.setSizes([650, 430])
        layout.addWidget(split, 1)

        footer = QLabel(
            "Read-only inventory and source viewer. Compiled objects.qvm files are not decoded or rendered."
        )
        footer.setWordWrap(True)
        layout.addWidget(footer)

    def choose_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select IGI 2 PC or missions folder")
        if folder:
            self.root_path = Path(folder)
            self.refresh()

    def refresh(self):
        if not self.root_path:
            return
        try:
            self.missions = discover_missions(self.root_path)
        except (OSError, ValueError) as exc:
            QMessageBox.warning(self, "Mission scan failed", str(exc))
            return
        self.path_label.setText(str(self.root_path))
        self.table.setRowCount(len(self.missions))
        for row, mission in enumerate(self.missions):
            values = [
                mission["name"], mission["group"],
                "Available" if mission["has_source"] else "—",
                "Available" if mission["has_compiled"] else "—",
            ]
            for col, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setData(Qt.ItemDataRole.UserRole, row)
                self.table.setItem(row, col, item)
        self.details.setPlainText(
            f"Found {len(self.missions)} mission folders under the selected installation.\n"
            "Select a row to inspect the files present in that mission."
        )
        self.open_source_button.setEnabled(False)

    def show_selected(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self.missions):
            self.open_source_button.setEnabled(False)
            return
        mission = self.missions[row]
        source_names = [name for name in mission["files"] if name.casefold() in {"objects.qsc", "mission.qsc"}]
        self.open_source_button.setEnabled(bool(source_names))
        self.details.setPlainText(
            f"MISSION: {mission['name']}\n"
            f"GROUP: {mission['group']}\n"
            f"FOLDER: {mission['path']}\n\n"
            "LEVEL FILES:\n" + "\n".join("  " + name for name in mission["files"]) + "\n\n"
            "READABLE QSC SOURCE: " + (", ".join(source_names) if source_names else "Not found") + "\n"
            "COMPILED OBJECT FILE: " + ("Present" if mission["has_compiled"] else "Not found") + "\n\n"
            "Only readable QSC text can be previewed. No mission files are changed."
        )

    def open_source(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self.missions):
            return
        mission = self.missions[row]
        candidates = [
            Path(mission["path"]) / name
            for name in ("objects.qsc", "mission.qsc")
            if (Path(mission["path"]) / name).is_file()
        ]
        if not candidates:
            QMessageBox.information(self, "No readable source", "This mission folder has no recognized QSC source file.")
            return
        if len(candidates) == 1:
            QscSourceViewerDialog(candidates[0], self).exec()
            return
        names = [path.name for path in candidates]
        from PySide6.QtWidgets import QInputDialog
        selected, ok = QInputDialog.getItem(self, "Choose source file", "Readable source:", names, 0, False)
        if ok:
            QscSourceViewerDialog(candidates[names.index(selected)], self).exec()
