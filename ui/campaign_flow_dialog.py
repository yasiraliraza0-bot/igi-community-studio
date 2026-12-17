"""Interactive visual campaign graph with movable mission nodes."""
from pathlib import Path
from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtSvg import QSvgGenerator
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QGraphicsView,
    QGraphicsScene, QGraphicsItem, QGraphicsRectItem, QGraphicsSimpleTextItem, QGraphicsPathItem,
    QGraphicsPolygonItem, QFileDialog, QMessageBox, QInputDialog
)
from modules.campaign_manager import add_mission, add_link
from ui.mission_map_preview_dialog import MissionMapPreviewDialog

NODE_W, NODE_H = 230, 104
GAP_X, GAP_Y = 105, 78
MIN_COORD, MAX_COORD = -100000.0, 100000.0


def calculate_positions(missions, links):
    """Create a stable automatic layout for a campaign graph."""
    ordered = sorted(missions, key=lambda m: (m.get("order", 0), m.get("name", "").casefold()))
    if not ordered:
        return {}, QRectF(0, 0, 600, 360)
    ids = {m["id"] for m in ordered}
    incoming = {mid: [] for mid in ids}
    for edge in links:
        if edge.get("from") in ids and edge.get("to") in ids:
            incoming[edge["to"]].append(edge["from"])
    depth = {}
    for _ in range(len(ordered)):
        changed = False
        for mission in ordered:
            mid = mission["id"]
            candidates = [depth.get(src, 0) + 1 for src in incoming[mid] if src != mid]
            value = max(candidates, default=0)
            if value > depth.get(mid, 0):
                depth[mid] = value
                changed = True
        if not changed:
            break
    columns = {}
    for mission in ordered:
        columns.setdefault(depth.get(mission["id"], 0), []).append(mission)
    positions = {}
    max_rows = max(len(items) for items in columns.values())
    for col, items in columns.items():
        for row, mission in enumerate(items):
            positions[mission["id"]] = QPointF(55 + col * (NODE_W + GAP_X),
                                               55 + row * (NODE_H + GAP_Y))
    width = max(600, 110 + (max(columns) + 1) * (NODE_W + GAP_X))
    height = max(360, 110 + max_rows * (NODE_H + GAP_Y))
    return positions, QRectF(0, 0, width, height)


class CampaignNodeItem(QGraphicsRectItem):
    """Movable/selectable mission card; child labels move with the card."""
    def __init__(self, mission, position, dialog):
        super().__init__(QRectF(0, 0, NODE_W, NODE_H))
        self.mission_id = mission["id"]
        self.dialog = dialog
        self.setPen(QPen(QColor("#477fa5"), 1.7))
        self.setBrush(QBrush(QColor("#202d39")))
        self.setZValue(5)
        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable
            | QGraphicsItem.GraphicsItemFlag.ItemIsSelectable
            | QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        self.setPos(position)
        title = QGraphicsSimpleTextItem(mission.get("name", "Untitled Mission"), self)
        title.setBrush(QBrush(QColor("#f2f6fa")))
        title.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        title.setPos(13, 12)
        status = QGraphicsSimpleTextItem(
            f'{mission.get("id", "")}  •  {mission.get("status", "Planned")}', self
        )
        status.setBrush(QBrush(QColor("#8fc7e8")))
        status.setFont(QFont("Segoe UI", 8))
        status.setPos(13, 43)
        detail = "Mission design linked" if mission.get("mission_file") else "No mission design linked"
        footer = QGraphicsSimpleTextItem(detail, self)
        footer.setBrush(QBrush(QColor("#aab8c5")))
        footer.setFont(QFont("Segoe UI", 8))
        footer.setPos(13, 68)

    def itemChange(self, change, value):
        result = super().itemChange(change, value)
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            self.dialog._node_moved(self.mission_id, self.pos())
        return result



class CampaignGraphView(QGraphicsView):
    """Mission cards use left-drag; middle-drag pans the graph."""
    def __init__(self, scene, parent=None):
        super().__init__(scene, parent)
        self._pan_anchor = None

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.MiddleButton:
            self._pan_anchor = event.position().toPoint()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._pan_anchor is not None:
            current = event.position().toPoint()
            delta = current - self._pan_anchor
            self._pan_anchor = current
            self.horizontalScrollBar().setValue(self.horizontalScrollBar().value() - delta.x())
            self.verticalScrollBar().setValue(self.verticalScrollBar().value() - delta.y())
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.MiddleButton and self._pan_anchor is not None:
            self._pan_anchor = None
            self.unsetCursor()
            event.accept()
            return
        super().mouseReleaseEvent(event)


class CampaignFlowDialog(QDialog):
    def __init__(self, campaign, parent=None):
        super().__init__(parent)
        self.campaign = campaign
        self.campaign.setdefault("layout", {})
        self.nodes = {}
        self.edges = {}
        self.edge_labels = {}
        self.arrows = {}
        self.setWindowTitle("Interactive Campaign Graph — " + campaign.get("title", "Campaign"))
        self.resize(1180, 790)
        root = QVBoxLayout(self)
        heading = QLabel("INTERACTIVE CAMPAIGN GRAPH  •  DRAG NODES, SELECT TWO, THEN CONNECT")
        heading.setObjectName("SectionTitle")
        root.addWidget(heading)
        self.hint = QLabel("Drag mission cards to arrange them. Ctrl-click two cards to connect; middle-drag to pan.")
        self.hint.setObjectName("MetricNote")
        root.addWidget(self.hint)
        self.scene = QGraphicsScene(self)
        self.view = CampaignGraphView(self.scene)
        self.view.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.view.setDragMode(QGraphicsView.DragMode.NoDrag)
        self.view.setBackgroundBrush(QBrush(QColor("#111820")))
        self.view.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.FullViewportUpdate)
        root.addWidget(self.view, 1)
        controls = QHBoxLayout()
        add = QPushButton("＋ Add Mission")
        connect = QPushButton("Connect Selected")
        preview = QPushButton("Preview Selected Map")
        remove = QPushButton("Remove Selected")
        arrange = QPushButton("Auto Arrange")
        zoom_in = QPushButton("＋ Zoom")
        zoom_out = QPushButton("－ Zoom")
        fit = QPushButton("Fit All")
        export = QPushButton("Export SVG…")
        close = QPushButton("Done")
        add.clicked.connect(self._add_mission)
        connect.clicked.connect(self._connect_selected)
        preview.clicked.connect(self._preview_selected_map)
        remove.clicked.connect(self._remove_selected)
        arrange.clicked.connect(self._auto_arrange)
        zoom_in.clicked.connect(lambda: self.view.scale(1.2, 1.2))
        zoom_out.clicked.connect(lambda: self.view.scale(1 / 1.2, 1 / 1.2))
        fit.clicked.connect(self._fit)
        export.clicked.connect(self._export_svg)
        close.clicked.connect(self.accept)
        for button in (add, connect, preview, remove, arrange, zoom_in, zoom_out, fit, export, close):
            controls.addWidget(button)
        root.addLayout(controls)
        self._draw()
        self._fit()

    def _preview_selected_map(self):
        selected = [item for item in self.scene.selectedItems() if isinstance(item, CampaignNodeItem)]
        if len(selected) != 1:
            QMessageBox.information(self, "Select one mission", "Select exactly one mission card to preview its linked map.")
            return
        mission = next((item for item in self.campaign.get("missions", [])
                        if item.get("id") == selected[0].mission_id), None)
        if mission is None:
            QMessageBox.warning(self, "Mission unavailable", "The selected campaign mission could not be found.")
            return
        MissionMapPreviewDialog(mission, self).exec()

    def _node_moved(self, mission_id, position):
        self.campaign["layout"][mission_id] = [float(position.x()), float(position.y())]
        self._update_edges()
        self._update_scene_bounds()

    def _update_scene_bounds(self):
        bounds = self.scene.itemsBoundingRect().adjusted(-90, -90, 90, 90)
        self.scene.setSceneRect(bounds.united(QRectF(0, 0, 600, 360)))

    def _edge_geometry(self, source_id, target_id):
        source = self.nodes.get(source_id)
        target = self.nodes.get(target_id)
        if source is None or target is None:
            return None
        a = source.pos()
        b = target.pos()
        start = QPointF(a.x() + NODE_W, a.y() + NODE_H / 2)
        end = QPointF(b.x(), b.y() + NODE_H / 2)
        path = QPainterPath(start)
        bend = (start.x() + end.x()) / 2
        path.cubicTo(QPointF(bend, start.y()), QPointF(bend, end.y()), end)
        direction = end - QPointF(bend, end.y())
        length = max(1.0, (direction.x() ** 2 + direction.y() ** 2) ** 0.5)
        ux, uy = direction.x() / length, direction.y() / length
        base = QPointF(end.x() - ux * 13, end.y() - uy * 13)
        perp = QPointF(-uy * 5, ux * 5)
        return path, QPolygonF([end, base + perp, base - perp]), QPointF(bend, (start.y() + end.y()) / 2 - 20)

    def _draw(self):
        self.scene.clear()
        self.nodes.clear()
        self.edges.clear()
        self.edge_labels.clear()
        self.arrows.clear()
        missions = self.campaign.get("missions", [])
        links = self.campaign.get("links", [])
        automatic, bounds = calculate_positions(missions, links)
        stored = self.campaign.get("layout", {})
        for mission in missions:
            saved = stored.get(mission["id"])
            if isinstance(saved, (list, tuple)) and len(saved) == 2:
                position = QPointF(float(saved[0]), float(saved[1]))
            else:
                position = automatic[mission["id"]]
            self.nodes[mission["id"]] = CampaignNodeItem(mission, position, self)
        for edge_index, edge in enumerate(links):
            edge_id = str(edge_index)
            line = QGraphicsPathItem()
            line.setPen(QPen(QColor("#69b9e7"), 2.2))
            line.setZValue(1)
            arrow = QGraphicsPolygonItem()
            arrow.setPen(QPen(QColor("#69b9e7")))
            arrow.setBrush(QBrush(QColor("#69b9e7")))
            arrow.setZValue(2)
            label = QGraphicsSimpleTextItem(str(edge.get("condition", "")))
            label.setBrush(QBrush(QColor("#d9e7f2")))
            label.setFont(QFont("Segoe UI", 8))
            label.setZValue(3)
            self.scene.addItem(line)
            self.scene.addItem(arrow)
            self.scene.addItem(label)
            self.edges[edge_id] = (edge["from"], edge["to"], line)
            self.arrows[edge_id] = arrow
            self.edge_labels[edge_id] = label
        for node in self.nodes.values():
            self.scene.addItem(node)
        self._update_edges()
        self._update_scene_bounds()
        if not missions:
            item = self.scene.addSimpleText("No missions yet — click Add Mission to create the first card.")
            item.setBrush(QBrush(QColor("#dce6ee")))
            item.setFont(QFont("Segoe UI", 12))
            item.setPos(40, 40)

    def _update_edges(self):
        for edge_id, (source_id, target_id, line) in self.edges.items():
            geometry = self._edge_geometry(source_id, target_id)
            if geometry is None:
                continue
            path, arrow_points, label_pos = geometry
            line.setPath(path)
            self.arrows[edge_id].setPolygon(arrow_points)
            self.edge_labels[edge_id].setPos(label_pos)

    def _add_mission(self):
        name, accepted = QInputDialog.getText(self, "Add campaign mission", "Mission name:")
        if not accepted:
            return
        try:
            mission_id = add_mission(self.campaign, name)
        except ValueError as exc:
            QMessageBox.warning(self, "Cannot add mission", str(exc))
            return
        existing = [node.pos().y() for node in self.nodes.values()]
        x = max((node.pos().x() for node in self.nodes.values()), default=55.0)
        y = max(existing, default=55.0) + NODE_H + GAP_Y if existing else 55.0
        self.campaign["layout"][mission_id] = [x, y]
        self._draw()
        self.nodes[mission_id].setSelected(True)
        self._update_scene_bounds()

    def _connect_selected(self):
        selected = [item for item in self.scene.selectedItems() if isinstance(item, CampaignNodeItem)]
        if len(selected) != 2:
            QMessageBox.information(self, "Select two missions", "Ctrl-click exactly two mission cards, then choose Connect Selected.")
            return
        order = {m["id"]: m.get("order", 0) for m in self.campaign["missions"]}
        source, target = sorted(selected, key=lambda node: order.get(node.mission_id, 0))
        condition, accepted = QInputDialog.getText(self, "Create campaign branch", f"Branch condition ({source.mission_id} → {target.mission_id}):", text="Complete")
        if not accepted:
            return
        try:
            add_link(self.campaign, source.mission_id, target.mission_id, condition)
        except ValueError as exc:
            QMessageBox.warning(self, "Cannot connect missions", str(exc))
            return
        self._draw()
        self.nodes[target.mission_id].setSelected(True)
        self.hint.setText(f"Connected {source.mission_id} → {target.mission_id}. Drag cards to refine the layout.")

    def _remove_selected(self):
        selected = [item for item in self.scene.selectedItems() if isinstance(item, CampaignNodeItem)]
        if not selected:
            QMessageBox.information(self, "Select missions", "Select one or more mission cards first.")
            return
        names = {m["id"]: m["name"] for m in self.campaign["missions"]}
        answer = QMessageBox.question(
            self, "Remove selected missions",
            "Remove " + ", ".join(names.get(item.mission_id, item.mission_id) for item in selected)
            + " and their campaign links? Mission design JSON files will not be deleted.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        removed = {item.mission_id for item in selected}
        self.campaign["missions"] = [m for m in self.campaign["missions"] if m["id"] not in removed]
        self.campaign["links"] = [e for e in self.campaign["links"]
                                  if e["from"] not in removed and e["to"] not in removed]
        for mission_id in removed:
            self.campaign["layout"].pop(mission_id, None)
        self._draw()

    def _auto_arrange(self):
        self.campaign["layout"] = {}
        self._draw()
        self._fit()

    def _fit(self):
        self.view.resetTransform()
        self.view.fitInView(self.scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)

    def _export_svg(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Export campaign flowchart", "campaign_flowchart.svg", "SVG files (*.svg)"
        )
        if not path:
            return
        if not path.lower().endswith(".svg"):
            path += ".svg"
        painter = None
        try:
            generator = QSvgGenerator()
            generator.setFileName(path)
            rect = self.scene.sceneRect().toRect()
            generator.setSize(rect.size())
            generator.setViewBox(rect)
            generator.setTitle(self.campaign.get("title", "Campaign") + " Flowchart")
            painter = QPainter(generator)
            self.scene.render(painter)
            painter.end()
            painter = None
            QMessageBox.information(self, "Flowchart exported", "Saved: " + path)
        except (OSError, RuntimeError) as exc:
            if painter is not None:
                painter.end()
            QMessageBox.critical(self, "Export failed", str(exc))
