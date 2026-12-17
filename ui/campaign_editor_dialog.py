"""Visual campaign-level editor for organizing mission plans."""
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QPushButton,
    QLineEdit, QTextEdit, QComboBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QAbstractItemView, QFileDialog, QMessageBox, QInputDialog)
from modules.campaign_manager import (new_campaign, add_mission, add_link, validate_campaign,
    save_campaign, load_campaign, export_campaign_brief)
from ui.mission_editor_studio_dialog import MissionEditorStudioDialog
from ui.campaign_flow_dialog import CampaignFlowDialog
from ui.campaign_map_overview_dialog import CampaignMapOverviewDialog
from ui.campaign_readiness_dialog import CampaignReadinessDialog
from ui.mission_review_dialog import MissionReviewDialog

class CampaignEditorDialog(QDialog):
    def __init__(self, parent=None, suggested_folder=None):
        super().__init__(parent)
        self.setWindowTitle("Visual Campaign Editor")
        self.resize(1050, 720)
        self.folder = Path(suggested_folder or Path.home() / "IGI-Designs")
        self.data = new_campaign()
        root = QVBoxLayout(self)
        heading = QLabel("VISUAL CAMPAIGN EDITOR  •  ORGANIZE MULTIPLE MISSION PLANS")
        heading.setObjectName("SectionTitle")
        root.addWidget(heading)
        form = QFormLayout()
        self.title = QLineEdit(self.data["title"])
        self.author = QLineEdit()
        self.description = QTextEdit()
        self.description.setMaximumHeight(75)
        form.addRow("Campaign title", self.title)
        form.addRow("Author", self.author)
        form.addRow("Campaign summary", self.description)
        root.addLayout(form)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "Order", "Mission", "Status", "Mission design JSON"])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        root.addWidget(self.table, 1)
        edit = QHBoxLayout()
        self.name = QLineEdit()
        self.name.setPlaceholderText("Mission name")
        self.order = QLineEdit()
        self.order.setPlaceholderText("Order (auto)")
        self.status = QComboBox()
        self.status.addItems(["Planned", "In Design", "Ready", "Complete"])
        self.mission_file = QLineEdit()
        self.mission_file.setPlaceholderText("Optional path to mission map JSON")
        browse = QPushButton("Browse…")
        browse.clicked.connect(self._browse)
        edit.addWidget(self.name, 2)
        edit.addWidget(self.order, 1)
        edit.addWidget(self.status, 1)
        edit.addWidget(self.mission_file, 3)
        edit.addWidget(browse)
        root.addLayout(edit)
        row = QHBoxLayout()
        for label, fn in (("Add Mission", self._add), ("Update Selected", self._update), ("Remove Selected", self._remove)):
            button = QPushButton(label); button.clicked.connect(fn); row.addWidget(button)
        root.addLayout(row)
        mission_actions = QHBoxLayout()
        open_design = QPushButton("Open Selected Mission Design")
        open_design.clicked.connect(self._open_selected_design)
        create_design = QPushButton("Create / Edit Selected Mission")
        create_design.clicked.connect(self._create_edit_selected_design)
        mission_actions.addWidget(open_design)
        mission_actions.addWidget(create_design)
        root.addLayout(mission_actions)
        flow_button = QPushButton("View Campaign Flowchart…")
        flow_button.clicked.connect(self._show_flowchart)
        root.addWidget(flow_button)
        map_overview = QPushButton("Campaign Mission Map Overview…")
        map_overview.clicked.connect(self._show_map_overview)
        root.addWidget(map_overview)
        readiness = QPushButton("Campaign Readiness Dashboard…")
        readiness.clicked.connect(self._show_readiness)
        root.addWidget(readiness)
        review_button = QPushButton("Mission QA Review Board…")
        review_button.clicked.connect(self._review_selected_mission)
        root.addWidget(review_button)
        branch = QHBoxLayout()
        self.source = QComboBox()
        self.target = QComboBox()
        self.condition = QLineEdit()
        self.condition.setPlaceholderText("Branch condition, e.g. optional route chosen")
        connect = QPushButton("＋ Add Branch")
        connect.clicked.connect(self._add_branch)
        branch.addWidget(self.source, 1); branch.addWidget(self.target, 1)
        branch.addWidget(self.condition, 3); branch.addWidget(connect)
        root.addLayout(branch)
        self.links = QTableWidget(0, 3)
        self.links.setHorizontalHeaderLabels(["From", "To", "Condition"])
        self.links.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.links.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.links.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.links.setMaximumHeight(150)
        self.links.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        root.addWidget(self.links)
        actions = QHBoxLayout()
        for label, fn in (("New", self._new), ("Open JSON…", self._open), ("Save JSON…", self._save),
                          ("Export Campaign Brief…", self._export), ("Validate", self._validate)):
            button = QPushButton(label); button.clicked.connect(fn); actions.addWidget(button)
        root.addLayout(actions)
        self.note = QLabel("Mission design paths are references only. The editor does not modify mission files or compile game campaigns.")
        self.note.setWordWrap(True)
        self.note.setObjectName("MetricNote")
        root.addWidget(self.note)
        self.table.itemSelectionChanged.connect(self._select)
        self._refresh()

    def _show_flowchart(self):
        self._sync_meta()
        issues = validate_campaign(self.data)
        if issues:
            QMessageBox.warning(self, "Cannot draw flowchart", "\\n".join(issues))
            return
        CampaignFlowDialog(self.data, self).exec()
        self._refresh()

    def _show_map_overview(self):
        self._sync_meta()
        issues = validate_campaign(self.data)
        if issues:
            QMessageBox.warning(self, "Cannot audit campaign maps", "\\n".join(issues))
            return
        CampaignMapOverviewDialog(self.data, self).exec()

    def _show_readiness(self):
        self._sync_meta()
        issues = validate_campaign(self.data)
        if issues:
            QMessageBox.warning(self, "Cannot review campaign", "\\n".join(issues))
            return
        CampaignReadinessDialog(self.data, self).exec()

    def _review_selected_mission(self):
        mission = self._selected()
        if not mission:
            QMessageBox.information(self, "Select a mission", "Choose a campaign mission first.")
            return
        mission_file = mission.get("mission_file", "").strip()
        review_path = Path(mission_file).with_suffix(".review.json") if mission_file else None
        try:
            MissionReviewDialog(mission["name"], review_path, self).exec()
        except (OSError, ValueError, KeyError) as exc:
            QMessageBox.critical(self, "Cannot open mission review", str(exc))

    def _sync_meta(self):
        self.data["title"] = self.title.text().strip() or "Untitled Campaign"
        self.data["author"] = self.author.text().strip()[:80]
        self.data["description"] = self.description.toPlainText().strip()[:2000]

    def _refresh(self, selected=None):
        self.table.setRowCount(0)
        for mission in sorted(self.data["missions"], key=lambda m: (m["order"], m["name"].casefold())):
            r = self.table.rowCount(); self.table.insertRow(r)
            for c, value in enumerate([mission["id"], mission["order"], mission["name"], mission["status"], mission["mission_file"]]):
                self.table.setItem(r, c, QTableWidgetItem(str(value)))
            self.table.item(r, 0).setData(Qt.ItemDataRole.UserRole, mission["id"])
        self.source.clear(); self.target.clear()
        for mission in self.data["missions"]:
            self.source.addItem(mission["name"], mission["id"])
            self.target.addItem(mission["name"], mission["id"])
        self.links.setRowCount(0)
        names = {m["id"]: m["name"] for m in self.data["missions"]}
        for link in self.data["links"]:
            r = self.links.rowCount(); self.links.insertRow(r)
            for c, value in enumerate([names.get(link["from"], link["from"]), names.get(link["to"], link["to"]), link["condition"]]):
                self.links.setItem(r, c, QTableWidgetItem(value))
        if selected:
            for r in range(self.table.rowCount()):
                if self.table.item(r, 0).data(Qt.ItemDataRole.UserRole) == selected:
                    self.table.selectRow(r); break

    def _selected(self):
        r = self.table.currentRow()
        if r < 0: return None
        mid = self.table.item(r, 0).data(Qt.ItemDataRole.UserRole)
        return next((m for m in self.data["missions"] if m["id"] == mid), None)

    def _select(self):
        mission = self._selected()
        if mission:
            self.name.setText(mission["name"])
            self.order.setText(str(mission["order"]))
            self.status.setCurrentText(mission["status"])
            self.mission_file.setText(mission["mission_file"])

    def _browse(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select mission design JSON", str(self.folder), "JSON files (*.json)")
        if path: self.mission_file.setText(path)

    def _add(self):
        try:
            order = int(self.order.text()) if self.order.text().strip() else None
            mid = add_mission(self.data, self.name.text(), self.mission_file.text(), order, self.status.currentText())
            self._refresh(mid)
        except (ValueError, TypeError) as exc: QMessageBox.warning(self, "Cannot add mission", str(exc))

    def _update(self):
        mission = self._selected()
        if not mission:
            QMessageBox.information(self, "Select mission", "Choose a mission first."); return
        try: order = int(self.order.text())
        except ValueError:
            QMessageBox.warning(self, "Invalid order", "Enter a whole-number mission order."); return
        old = mission["name"]
        name = self.name.text().strip()
        if not name or len(name) > 120 or any(m is not mission and m["name"].casefold() == name.casefold() for m in self.data["missions"]):
            QMessageBox.warning(self, "Invalid name", "Mission names must be unique and contain 1–120 characters."); return
        mission.update({"name": name, "order": order, "status": self.status.currentText(),
                        "mission_file": self.mission_file.text().strip()[:500]})
        issues = validate_campaign(self.data)
        if issues:
            QMessageBox.warning(self, "Invalid mission", "\n".join(issues)); return
        self._refresh(mission["id"])

    def _open_selected_design(self):
        mission = self._selected()
        if not mission:
            QMessageBox.information(self, "Select a mission", "Choose a campaign mission first."); return
        path = mission.get("mission_file", "")
        if not path or not Path(path).is_file():
            QMessageBox.warning(self, "Mission design not found", "This campaign entry has no existing mission design JSON. Use Create / Edit Selected Mission to create one.")
            return
        try:
            editor = MissionEditorStudioDialog(self, suggested_folder=str(Path(path).parent))
            editor.load_from_path(path)
            editor.exec()
            if editor.current_file:
                mission["mission_file"] = editor.current_file
                self._refresh(mission["id"])
        except (OSError, ValueError, KeyError) as exc:
            QMessageBox.critical(self, "Cannot open mission design", str(exc))

    def _create_edit_selected_design(self):
        mission = self._selected()
        if not mission:
            QMessageBox.information(self, "Select a mission", "Choose a campaign mission first."); return
        folder = Path(mission.get("mission_file") or self.folder / "missions")
        if folder.suffix.lower() == ".json": folder = folder.parent
        editor = MissionEditorStudioDialog(self, suggested_folder=str(folder))
        path = mission.get("mission_file", "")
        if path and Path(path).is_file():
            try: editor.load_from_path(path)
            except (OSError, ValueError, KeyError) as exc:
                QMessageBox.critical(self, "Cannot open mission design", str(exc)); return
        editor.exec()
        if editor.current_file:
            mission["mission_file"] = editor.current_file
            mission["status"] = "In Design" if mission["status"] == "Planned" else mission["status"]
            self.status.setCurrentText(mission["status"])
            self.mission_file.setText(editor.current_file)
            self._refresh(mission["id"])

    def _remove(self):
        mission = self._selected()
        if not mission: return
        mid = mission["id"]
        self.data["missions"] = [m for m in self.data["missions"] if m["id"] != mid]
        self.data["links"] = [e for e in self.data["links"] if mid not in (e["from"], e["to"])]
        self._refresh()

    def _add_branch(self):
        try:
            add_link(self.data, self.source.currentData(), self.target.currentData(), self.condition.text())
            self._refresh()
        except ValueError as exc: QMessageBox.warning(self, "Cannot add branch", str(exc))

    def _new(self):
        self.data = new_campaign()
        self.title.clear(); self.author.clear(); self.description.clear()
        self._refresh()

    def _open(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open campaign", str(self.folder), "JSON files (*.json)")
        if not path: return
        try:
            self.data = load_campaign(path)
            self.title.setText(self.data["title"]); self.author.setText(self.data.get("author", ""))
            self.description.setPlainText(self.data.get("description", ""))
            self._refresh()
        except (OSError, ValueError) as exc: QMessageBox.critical(self, "Open failed", str(exc))

    def _save(self):
        self._sync_meta()
        path, _ = QFileDialog.getSaveFileName(self, "Save campaign", str(self.folder / "campaign.json"), "JSON files (*.json)")
        if not path: return
        if not path.lower().endswith(".json"): path += ".json"
        try: QMessageBox.information(self, "Saved", save_campaign(self.data, path))
        except (OSError, ValueError) as exc: QMessageBox.critical(self, "Save failed", str(exc))

    def _export(self):
        self._sync_meta()
        path, _ = QFileDialog.getSaveFileName(self, "Export campaign brief", str(self.folder / "campaign_brief.md"), "Markdown files (*.md)")
        if not path: return
        if not path.lower().endswith(".md"): path += ".md"
        try: QMessageBox.information(self, "Exported", export_campaign_brief(self.data, path))
        except (OSError, ValueError) as exc: QMessageBox.critical(self, "Export failed", str(exc))

    def _validate(self):
        self._sync_meta()
        issues = validate_campaign(self.data)
        missing = [m["name"] for m in self.data["missions"]
                   if m.get("mission_file") and not Path(m["mission_file"]).is_file()]
        issues.extend("Missing mission design file: " + name for name in missing)
        if issues:
            QMessageBox.warning(self, "Campaign validation", "\\n".join(issues))
        else:
            QMessageBox.information(
                self, "Campaign validation",
                f"Campaign is valid: {len(self.data['missions'])} missions, "
                f"{len(self.data['links'])} branches. All linked design files exist."
            )
