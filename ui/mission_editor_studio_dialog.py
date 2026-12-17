"""Interactive visual mission-map editor."""
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtGui import QBrush, QColor, QPen, QPainter
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel,
    QPushButton, QLineEdit, QComboBox, QTextEdit, QListWidget, QListWidgetItem,
    QGraphicsView, QGraphicsScene, QGraphicsRectItem, QGraphicsTextItem, QFileDialog,
    QMessageBox, QSplitter, QWidget, QInputDialog, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView)
from modules.mission_map import new_map, add_zone, add_connection, add_objective, create_template, validate_map, save_map, load_map, export_map_svg, export_objectives_csv, export_mission_brief, ZONE_TYPES

class ZoneItem(QGraphicsRectItem):
    def __init__(self, zone, changed):
        super().__init__(0, 0, 170, 70)
        self.zone_id = zone["id"]
        self.changed = changed
        self.setBrush(QBrush(QColor({"Start":"#267b68","Objective":"#246ca5","Extraction":"#986d2d","Checkpoint":"#6853a0"}.get(zone["type"], "#344a60"))))
        self.setPen(QPen(QColor("#9bbbd5"), 1.5))
        self.setRect(0, 0, 170, 70)
        self.setPos(zone["x"], zone["y"])
        self.setFlags(QGraphicsRectItem.GraphicsItemFlag.ItemIsMovable | QGraphicsRectItem.GraphicsItemFlag.ItemIsSelectable | QGraphicsRectItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        self.setData(0, self.zone_id)
        self.title = QGraphicsTextItem(zone["name"], self)
        self.title.setDefaultTextColor(QColor("#ffffff"))
        self.title.setPos(10, 7)
        self.subtitle = QGraphicsTextItem(zone["type"], self)
        self.subtitle.setDefaultTextColor(QColor("#d6e5f2"))
        self.subtitle.setPos(10, 35)
    def itemChange(self, change, value):
        if change == QGraphicsRectItem.GraphicsItemChange.ItemPositionHasChanged:
            self.changed(self.zone_id, int(max(0,min(4000,value.x()))), int(max(0,min(4000,value.y()))))
        return super().itemChange(change, value)

class MissionEditorStudioDialog(QDialog):
    def __init__(self, parent=None, suggested_folder=None):
        super().__init__(parent)
        self.setWindowTitle("Mission Editor Studio — Visual Planner")
        self.resize(1250, 820)
        self.suggested_folder = Path(suggested_folder or Path.home() / "IGI-Designs")
        self.current_file = None
        self.data = new_map()
        root = QVBoxLayout(self)
        top = QHBoxLayout()
        heading = QLabel("MISSION EDITOR STUDIO")
        heading.setObjectName("SectionTitle")
        top.addWidget(heading)
        top.addStretch(1)
        self.title = QLineEdit(self.data["title"])
        self.title.setMaximumWidth(360)
        top.addWidget(QLabel("Map title"))
        top.addWidget(self.title)
        root.addLayout(top)
        split = QSplitter(Qt.Orientation.Horizontal)
        left = QWidget(); left_layout = QVBoxLayout(left)
        self.zone_list = QListWidget()
        self.zone_list.currentItemChanged.connect(self._select_zone)
        left_layout.addWidget(QLabel("MISSION ZONES"))
        left_layout.addWidget(self.zone_list, 1)
        self.zone_name = QLineEdit()
        self.zone_type = QComboBox(); self.zone_type.addItems(ZONE_TYPES)
        self.zone_notes = QTextEdit(); self.zone_notes.setMaximumHeight(95)
        form = QFormLayout()
        form.addRow("Zone name", self.zone_name)
        form.addRow("Zone type", self.zone_type)
        form.addRow("Design notes", self.zone_notes)
        left_layout.addLayout(form)
        row = QHBoxLayout()
        add_btn = QPushButton("＋ Add zone"); add_btn.clicked.connect(self._add_zone)
        remove_btn = QPushButton("Remove"); remove_btn.clicked.connect(self._remove_zone)
        row.addWidget(add_btn); row.addWidget(remove_btn); left_layout.addLayout(row)
        save_zone = QPushButton("Apply zone details"); save_zone.clicked.connect(self._apply_zone)
        left_layout.addWidget(save_zone)
        self.edge_items = []
        self.zone_items = {}
        self.scene = QGraphicsScene(0, 0, 1800, 1200)
        self.scene.setBackgroundBrush(QBrush(QColor("#0c141e")))
        self.view = QGraphicsView(self.scene)
        self.view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.view.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.view.setMinimumWidth(600)
        right = QWidget(); right_layout = QVBoxLayout(right)
        right_layout.addWidget(QLabel("VISUAL CANVAS  •  DRAG ZONES TO ARRANGE"))
        right_layout.addWidget(self.view, 1)
        connect_row = QHBoxLayout()
        self.from_zone = QComboBox(); self.to_zone = QComboBox()
        self.edge_label = QLineEdit(); self.edge_label.setPlaceholderText("Connection label (optional)")
        connect_btn = QPushButton("＋ Connect"); connect_btn.clicked.connect(self._connect)
        connect_row.addWidget(self.from_zone); connect_row.addWidget(self.to_zone); connect_row.addWidget(self.edge_label); connect_row.addWidget(connect_btn)
        right_layout.addLayout(connect_row)
        self.connections = QListWidget(); self.connections.setMaximumHeight(100)
        right_layout.addWidget(self.connections)
        split.addWidget(left); split.addWidget(right); split.setSizes([330, 850])
        root.addWidget(split, 1)
        actions = QHBoxLayout()
        for label, fn in (("New Map", self._new), ("Templates…", self._templates), ("Objectives…", self._objectives), ("Open JSON…", self._open), ("Save JSON…", self._save), ("Export SVG…", self._svg), ("Mission Brief…", self._brief), ("Validate", self._validate)):
            b = QPushButton(label); b.clicked.connect(fn); actions.addWidget(b)
        root.addLayout(actions)
        self.status = QLabel("Add zones, drag them on the canvas, then connect related areas.")
        self.status.setWordWrap(True); root.addWidget(self.status)
        note = QLabel("Planning canvas only. It does not create terrain, compile mission files or modify game data.")
        note.setObjectName("MetricNote"); root.addWidget(note)
        self._refresh()

    def _zone_moved(self, zone_id, x, y):
        for z in self.data["zones"]:
            if z["id"] == zone_id: z["x"], z["y"] = x, y
        from PySide6.QtCore import QLineF
        for edge, line_item in self.edge_items:
            a = self.zone_items.get(edge["from"]); b = self.zone_items.get(edge["to"])
            if a and b:
                line_item.setLine(QLineF(a.pos().x()+85, a.pos().y()+35, b.pos().x()+85, b.pos().y()+35))
    def _refresh(self, select_id=None):
        self.scene.clear(); self.zone_list.clear(); self.from_zone.clear(); self.to_zone.clear(); self.connections.clear()
        self.edge_items = []; self.zone_items = {}
        self.title.setText(self.data.get("title", ""))
        by_id = {z["id"]:z for z in self.data["zones"]}
        for z in self.data["zones"]:
            item = ZoneItem(z, self._zone_moved); self.scene.addItem(item); self.zone_items[z["id"]] = item
            row = QListWidgetItem(f'{z["name"]}  ·  {z["type"]}'); row.setData(Qt.ItemDataRole.UserRole,z["id"]); self.zone_list.addItem(row)
            self.from_zone.addItem(z["name"], z["id"]); self.to_zone.addItem(z["name"], z["id"])
        for edge in self.data["connections"]:
            a, b = by_id.get(edge["from"]), by_id.get(edge["to"])
            if a and b:
                from PySide6.QtCore import QPointF
                from PySide6.QtCore import QLineF
                line = self.scene.addLine(QLineF(a["x"]+85,a["y"]+35,b["x"]+85,b["y"]+35),QPen(QColor("#5d9dcc"),2))
                line.setZValue(-1); self.edge_items.append((edge, line))
            label = edge.get("label") or "connection"
            self.connections.addItem(f'{by_id.get(edge["from"],{}).get("name",edge["from"])}  →  {by_id.get(edge["to"],{}).get("name",edge["to"])}  ·  {label}')
        if select_id:
            for i in range(self.zone_list.count()):
                if self.zone_list.item(i).data(Qt.ItemDataRole.UserRole)==select_id:
                    self.zone_list.setCurrentRow(i); break
    def _selected_id(self):
        item=self.zone_list.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item else None
    def _select_zone(self, current, previous):
        if not current: return
        z=next((x for x in self.data["zones"] if x["id"]==current.data(Qt.ItemDataRole.UserRole)),None)
        if z:
            self.zone_name.setText(z["name"]); self.zone_type.setCurrentText(z["type"]); self.zone_notes.setPlainText(z.get("notes",""))
            for item in self.scene.items():
                if isinstance(item, ZoneItem): item.setSelected(item.zone_id==z["id"])
    def _add_zone(self):
        name, ok=QInputDialog.getText(self,"Add mission zone","Zone name:")
        if not ok: return
        try:
            zid=add_zone(self.data,name,"Area",120+len(self.data["zones"])*35,100+len(self.data["zones"])*25)
            self._refresh(zid); self.status.setText("Zone added. Drag it into position on the canvas.")
        except ValueError as exc: QMessageBox.warning(self,"Cannot add zone",str(exc))
    def _remove_zone(self):
        zid=self._selected_id()
        if not zid: return
        self.data["zones"]=[z for z in self.data["zones"] if z["id"]!=zid]
        self.data["connections"]=[e for e in self.data["connections"] if zid not in (e["from"],e["to"])]
        for objective in self.data.get("objectives", []):
            if objective.get("zone_id") == zid: objective["zone_id"] = ""
        self._refresh(); self.status.setText("Zone and its connections removed from this design.")
    def _apply_zone(self):
        zid=self._selected_id()
        if not zid: return
        z=next(x for x in self.data["zones"] if x["id"]==zid)
        name=self.zone_name.text().strip()
        if not name: QMessageBox.warning(self,"Invalid name","Zone name cannot be empty."); return
        if any(x["id"]!=zid and x["name"].casefold()==name.casefold() for x in self.data["zones"]):
            QMessageBox.warning(self,"Duplicate name","Zone names must be unique."); return
        z.update({"name":name[:80],"type":self.zone_type.currentText(),"notes":self.zone_notes.toPlainText()[:1000]})
        self._refresh(zid); self.status.setText("Zone details updated.")
    def _connect(self):
        try:
            add_connection(self.data,self.from_zone.currentData(),self.to_zone.currentData(),self.edge_label.text())
            self._refresh(); self.status.setText("Connection added.")
        except ValueError as exc: QMessageBox.warning(self,"Cannot connect zones",str(exc))

    def _templates(self):
        choice, ok = QInputDialog.getItem(self, "Mission templates", "Choose a starter layout:", ["Linear", "Branching", "Exploration"], 0, False)
        if not ok: return
        if self.data.get("zones") or self.data.get("objectives"):
            answer = QMessageBox.question(self, "Replace current map", "Load a template and replace the current unsaved map?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if answer != QMessageBox.StandardButton.Yes: return
        self.data = create_template(choice)
        self._refresh()
        self.status.setText(f"{choice} template loaded. Customize the zones and connections.")

    def _objectives(self):
        MissionObjectivesDialog(self.data, self).exec()
        self.status.setText(f"Mission objectives: {len(self.data.get('objectives', []))}")

    def _brief(self):
        self.data["title"] = self.title.text().strip() or "Untitled Mission Map"
        path, _ = QFileDialog.getSaveFileName(self, "Export mission brief", str(self.suggested_folder / "mission_brief.md"), "Markdown files (*.md)")
        if not path: return
        if not path.lower().endswith(".md"): path += ".md"
        try: self.status.setText("Brief exported: " + export_mission_brief(self.data, path))
        except (OSError, ValueError) as exc: QMessageBox.critical(self, "Brief export failed", str(exc))

    def load_from_path(self, path):
        """Load a campaign-linked mission design without showing another file picker."""
        self.data = load_map(path)
        self.current_file = str(Path(path).expanduser().resolve())
        self._refresh()
        self.status.setText("Opened: " + self.current_file)

    def _new(self):
        self.data=new_map(); self.current_file=None; self._refresh(); self.status.setText("New blank mission map.")
    def _open(self):
        path,_=QFileDialog.getOpenFileName(self,"Open mission map",str(self.suggested_folder),"JSON files (*.json)")
        if not path:return
        try:
            self.load_from_path(path)
        except Exception as exc: QMessageBox.critical(self,"Open failed",str(exc))
    def _save(self):
        self.data["title"]=self.title.text().strip() or "Untitled Mission Map"
        default_path = self.current_file or str(self.suggested_folder/"mission_map.json")
        path,_=QFileDialog.getSaveFileName(self,"Save mission map",default_path,"JSON files (*.json)")
        if not path:return
        if not path.lower().endswith(".json"):path+=".json"
        try:
            self.current_file = str(Path(path).expanduser().resolve())
            self.status.setText("Saved: "+save_map(self.data,path))
        except (OSError,ValueError) as exc:QMessageBox.critical(self,"Save failed",str(exc))
    def _svg(self):
        self.data["title"]=self.title.text().strip() or "Untitled Mission Map"
        path,_=QFileDialog.getSaveFileName(self,"Export mission map",str(self.suggested_folder/"mission_map.svg"),"SVG files (*.svg)")
        if not path:return
        if not path.lower().endswith(".svg"):path+=".svg"
        try:self.status.setText("Exported: "+export_map_svg(self.data,path))
        except (OSError,ValueError) as exc:QMessageBox.critical(self,"Export failed",str(exc))
    def _validate(self):
        self.data["title"]=self.title.text().strip() or "Untitled Mission Map"
        issues=validate_map(self.data)
        if issues:QMessageBox.warning(self,"Validation", "\n".join(issues))
        else:
            QMessageBox.information(self,"Validation","Mission map is valid.")
            self.status.setText(f'Valid map • {len(self.data["zones"])} zones • {len(self.data["connections"])} connections')

class MissionObjectivesDialog(QDialog):
    def __init__(self, data, parent=None):
        super().__init__(parent)
        self.data = data
        self.setWindowTitle("Mission Objectives")
        self.resize(900, 600)
        root = QVBoxLayout(self)
        root.addWidget(QLabel("OBJECTIVE TRACKER  •  DEFINE HIGH-LEVEL MISSION GOALS"))
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["ID", "Objective", "Category", "Priority", "Status", "Zone"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.itemSelectionChanged.connect(self._select)
        root.addWidget(self.table, 1)
        form = QFormLayout()
        self.title = QLineEdit()
        self.category = QComboBox(); self.category.addItems(["Primary", "Secondary", "Optional", "Narrative"])
        self.priority = QComboBox(); self.priority.addItems(["Low", "Normal", "High"])
        self.status = QComboBox(); self.status.addItems(["Planned", "In Design", "Ready", "Done"])
        self.zone = QComboBox()
        self.notes = QTextEdit(); self.notes.setMaximumHeight(70)
        form.addRow("Objective title", self.title)
        form.addRow("Category", self.category)
        form.addRow("Priority", self.priority)
        form.addRow("Status", self.status)
        form.addRow("Linked zone", self.zone)
        form.addRow("Notes", self.notes)
        root.addLayout(form)
        buttons = QHBoxLayout()
        for label, fn in (("Add", self._add), ("Update Selected", self._update), ("Remove Selected", self._remove), ("Export CSV…", self._csv)):
            button = QPushButton(label); button.clicked.connect(fn); buttons.addWidget(button)
        root.addLayout(buttons)
        self._refresh()

    def _refresh(self, selected_id=None):
        self.table.setRowCount(0)
        zones = {z["id"]: z["name"] for z in self.data["zones"]}
        for obj in self.data.get("objectives", []):
            row = self.table.rowCount(); self.table.insertRow(row)
            values = [obj["id"], obj["title"], obj["category"], obj["priority"], obj["status"], zones.get(obj.get("zone_id", ""), "Unassigned")]
            for col, value in enumerate(values):
                self.table.setItem(row, col, QTableWidgetItem(str(value)))
            self.table.item(row, 0).setData(Qt.ItemDataRole.UserRole, obj["id"])
        self.zone.clear(); self.zone.addItem("Unassigned", "")
        for z in self.data["zones"]: self.zone.addItem(z["name"], z["id"])
        if selected_id:
            for row in range(self.table.rowCount()):
                if self.table.item(row, 0).data(Qt.ItemDataRole.UserRole) == selected_id:
                    self.table.selectRow(row); break

    def _selected(self):
        row = self.table.currentRow()
        if row < 0: return None
        oid = self.table.item(row, 0).data(Qt.ItemDataRole.UserRole)
        return next((o for o in self.data.get("objectives", []) if o["id"] == oid), None)

    def _select(self):
        obj = self._selected()
        if not obj: return
        self.title.setText(obj["title"])
        self.category.setCurrentText(obj["category"])
        self.priority.setCurrentText(obj["priority"])
        self.status.setCurrentText(obj["status"])
        self.zone.setCurrentIndex(max(0, self.zone.findData(obj.get("zone_id", ""))))
        self.notes.setPlainText(obj.get("notes", ""))

    def _values(self):
        return (self.title.text().strip(), self.category.currentText(), self.priority.currentText(),
                self.status.currentText(), self.zone.currentData())

    def _add(self):
        try:
            oid = add_objective(self.data, *self._values())
            self.data["objectives"][-1]["notes"] = self.notes.toPlainText()[:1000]
            self._refresh(oid)
        except ValueError as exc: QMessageBox.warning(self, "Cannot add objective", str(exc))

    def _update(self):
        obj = self._selected()
        if not obj:
            QMessageBox.information(self, "Select an objective", "Choose an objective row first."); return
        title, category, priority, status, zone_id = self._values()
        if not title or len(title) > 160:
            QMessageBox.warning(self, "Invalid title", "Objective title must contain 1–160 characters."); return
        obj.update({"title": title, "category": category, "priority": priority, "status": status,
                    "zone_id": zone_id or "", "notes": self.notes.toPlainText()[:1000]})
        issues = validate_map(self.data)
        if issues:
            QMessageBox.warning(self, "Invalid objective", "\n".join(issues)); return
        self._refresh(obj["id"])

    def _remove(self):
        obj = self._selected()
        if not obj: return
        self.data["objectives"].remove(obj)
        self._refresh()

    def _csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export objectives", "mission_objectives.csv", "CSV files (*.csv)")
        if not path: return
        if not path.lower().endswith(".csv"): path += ".csv"
        try: QMessageBox.information(self, "Export complete", "Saved: " + export_objectives_csv(self.data, path))
        except (OSError, ValueError) as exc: QMessageBox.critical(self, "Export failed", str(exc))
