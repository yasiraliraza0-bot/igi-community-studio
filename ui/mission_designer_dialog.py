"""Mission and campaign design planner dialog."""
from pathlib import Path
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit,
    QTextEdit, QPushButton, QFileDialog, QMessageBox
)
from modules.mission_designer import build_design, save_design, load_design, export_markdown, export_flowchart

class MissionDesignerDialog(QDialog):
    def __init__(self, parent=None, suggested_folder=None):
        super().__init__(parent)
        self.setWindowTitle("Mission & Campaign Designer")
        self.resize(820, 760)
        self.suggested_folder = Path(suggested_folder or Path.home() / "IGI-Designs")
        self.current_data = None
        root = QVBoxLayout(self)
        heading = QLabel("MISSION & CAMPAIGN DESIGNER")
        heading.setObjectName("SectionTitle")
        root.addWidget(heading)
        intro = QLabel("Plan fictional levels, campaign order, objectives and narrative beats. Save editable JSON or export a Markdown design brief.")
        intro.setWordWrap(True)
        root.addWidget(intro)
        form = QFormLayout()
        self.title = QLineEdit()
        self.title.setPlaceholderText("e.g. Operation Sandstorm")
        self.campaign = QLineEdit()
        self.campaign.setPlaceholderText("Campaign name (optional)")
        self.setting = QTextEdit()
        self.setting.setMaximumHeight(65)
        self.summary = QTextEdit()
        self.summary.setMaximumHeight(85)
        self.missions = QTextEdit()
        self.missions.setPlaceholderText("One mission per line, in campaign order")
        self.objectives = QTextEdit()
        self.objectives.setPlaceholderText("One high-level gameplay objective per line")
        self.story = QTextEdit()
        self.story.setPlaceholderText("One narrative beat per line")
        self.flow = QTextEdit()
        self.flow.setPlaceholderText("Source mission | condition | destination mission")
        for widget in (self.missions, self.objectives, self.story):
            widget.setMinimumHeight(75)
        self.flow.setMinimumHeight(60)
        self.flow.setMaximumHeight(75)
        form.addRow("Document / mission title", self.title)
        form.addRow("Campaign", self.campaign)
        form.addRow("Fictional setting", self.setting)
        form.addRow("Story summary", self.summary)
        form.addRow("Mission order", self.missions)
        form.addRow("Objectives", self.objectives)
        form.addRow("Story beats", self.story)
        form.addRow("Branching mission flow", self.flow)
        root.addLayout(form)
        buttons = QHBoxLayout()
        for label, callback, primary in (
            ("Build / Update", self._build, True),
            ("Open JSON…", self._open, False),
            ("Save JSON…", self._save, False),
            ("Export Brief…", self._export, False),
            ("Export Flowchart…", self._export_flow, False),
        ):
            button = QPushButton(label)
            if primary:
                button.setObjectName("PrimaryButton")
            button.clicked.connect(callback)
            buttons.addWidget(button)
        root.addLayout(buttons)
        self.status = QLabel("Start a design or open an existing JSON document.")
        self.status.setWordWrap(True)
        root.addWidget(self.status)
        note = QLabel("This tool creates planning documents only. It does not decode, compile or modify proprietary IGI mission files.")
        note.setWordWrap(True)
        note.setObjectName("MetricNote")
        root.addWidget(note)

    def _build(self):
        try:
            self.current_data = build_design(
                self.title.text(), self.campaign.text(), self.setting.toPlainText(),
                self.summary.toPlainText(), self.missions.toPlainText(),
                self.objectives.toPlainText(), self.story.toPlainText(), self.flow.toPlainText()
            )
            self.status.setText(
                f"Design ready • {len(self.current_data['missions'])} missions • "
                f"{len(self.current_data['objectives'])} objectives • "
                f"{len(self.current_data['story_beats'])} story beats • "
                f"{len(self.current_data.get('flow', []))} branch links"
            )
        except ValueError as exc:
            QMessageBox.warning(self, "Design needs attention", str(exc))

    def _open(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open design document", str(self.suggested_folder), "JSON files (*.json)")
        if not path:
            return
        try:
            data = load_design(path)
            self.current_data = data
            self.title.setText(data.get("title", ""))
            self.campaign.setText(data.get("campaign", ""))
            self.setting.setPlainText(data.get("setting", ""))
            self.summary.setPlainText(data.get("summary", ""))
            self.missions.setPlainText("\n".join(data.get("missions", [])))
            self.objectives.setPlainText("\n".join(data.get("objectives", [])))
            self.story.setPlainText("\n".join(data.get("story_beats", [])))
            self.flow.setPlainText("\n".join(
                f"{link['from']} | {link['condition']} | {link['to']}"
                for link in data.get("flow", [])))
            self.status.setText("Opened: " + path)
        except (OSError, ValueError, Exception) as exc:
            QMessageBox.critical(self, "Could not open design", str(exc))

    def _save(self):
        if self.current_data is None:
            self._build()
        if self.current_data is None:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Save design document", str(self.suggested_folder / "mission_design.json"), "JSON files (*.json)")
        if not path:
            return
        if not path.lower().endswith(".json"):
            path += ".json"
        try:
            saved = save_design(self.current_data, path)
            self.status.setText("Saved: " + saved)
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Save failed", str(exc))

    def _export(self):
        if self.current_data is None:
            self._build()
        if self.current_data is None:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export design brief", str(self.suggested_folder / "mission_brief.md"), "Markdown files (*.md)")
        if not path:
            return
        if not path.lower().endswith(".md"):
            path += ".md"
        try:
            saved = export_markdown(self.current_data, path)
            self.status.setText("Exported: " + saved)
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Export failed", str(exc))

    def _export_flow(self):
        if self.current_data is None:
            self._build()
        if self.current_data is None:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Export mission flowchart", str(self.suggested_folder / "mission_flow.mmd"),
            "Mermaid flowchart (*.mmd);;Text files (*.txt)")
        if not path:
            return
        if not path.lower().endswith((".mmd", ".txt")):
            path += ".mmd"
        try:
            saved = export_flowchart(self.current_data, path)
            self.status.setText("Flowchart exported: " + saved)
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Flowchart export failed", str(exc))
