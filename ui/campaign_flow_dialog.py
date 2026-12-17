"""Read-only visual graph view for campaign mission links."""
from pathlib import Path
from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtSvg import QSvgGenerator
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QGraphicsView, QGraphicsScene, QGraphicsRectItem, QGraphicsSimpleTextItem,
    QFileDialog, QMessageBox)

NODE_W, NODE_H = 230, 104
GAP_X, GAP_Y = 105, 78

def calculate_positions(missions, links):
    """Place missions in order-based columns, keeping branch destinations visible."""
    ordered = sorted(missions, key=lambda m: (m.get("order", 0), m.get("name", "").casefold()))
    if not ordered:
        return {}, QRectF(0, 0, 600, 360)
    ids = {m["id"] for m in ordered}
    incoming = {mid: [] for mid in ids}
    for edge in links:
        if edge.get("from") in ids and edge.get("to") in ids:
            incoming[edge["to"]].append(edge["from"])
    depth = {}
    # Repeated relaxation supports ordinary branches; cycles are safely bounded.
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

class CampaignFlowDialog(QDialog):
    def __init__(self, campaign, parent=None):
        super().__init__(parent)
        self.campaign = campaign
        self.setWindowTitle("Campaign Flowchart — " + campaign.get("title", "Campaign"))
        self.resize(1100, 760)
        root = QVBoxLayout(self)
        heading = QLabel("CAMPAIGN FLOWCHART  •  MISSION ROUTES & BRANCH CONDITIONS")
        heading.setObjectName("SectionTitle")
        root.addWidget(heading)
        self.scene = QGraphicsScene(self)
        self.view = QGraphicsView(self.scene)
        self.view.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.view.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.view.setBackgroundBrush(QBrush(QColor("#111820")))
        self.view.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.FullViewportUpdate)
        root.addWidget(self.view, 1)
        controls = QHBoxLayout()
        zoom_in = QPushButton("＋ Zoom")
        zoom_out = QPushButton("－ Zoom")
        fit = QPushButton("Fit All")
        export = QPushButton("Export SVG…")
        close = QPushButton("Close")
        zoom_in.clicked.connect(lambda: self.view.scale(1.2, 1.2))
        zoom_out.clicked.connect(lambda: self.view.scale(1 / 1.2, 1 / 1.2))
        fit.clicked.connect(self._fit)
        export.clicked.connect(self._export_svg)
        close.clicked.connect(self.accept)
        for button in (zoom_in, zoom_out, fit, export, close):
            controls.addWidget(button)
        root.addLayout(controls)
        self._draw()
        self._fit()

    def _draw(self):
        self.scene.clear()
        missions = self.campaign.get("missions", [])
        links = self.campaign.get("links", [])
        positions, bounds = calculate_positions(missions, links)
        self.scene.setSceneRect(bounds)
        by_id = {m["id"]: m for m in missions}
        # Draw edges first so cards remain visually above the connectors.
        for edge in links:
            source, target = positions.get(edge.get("from")), positions.get(edge.get("to"))
            if source is None or target is None:
                continue
            start = QPointF(source.x() + NODE_W, source.y() + NODE_H / 2)
            end = QPointF(target.x(), target.y() + NODE_H / 2)
            path = QPainterPath(start)
            bend = (start.x() + end.x()) / 2
            path.cubicTo(QPointF(bend, start.y()), QPointF(bend, end.y()), end)
            line = self.scene.addPath(path, QPen(QColor("#69b9e7"), 2.2))
            line.setZValue(1)
            direction = end - QPointF(bend, end.y())
            length = max(1.0, (direction.x() ** 2 + direction.y() ** 2) ** 0.5)
            ux, uy = direction.x() / length, direction.y() / length
            tip = end
            base = QPointF(tip.x() - ux * 13, tip.y() - uy * 13)
            perp = QPointF(-uy * 5, ux * 5)
            arrow = QPolygonF([tip, base + perp, base - perp])
            self.scene.addPolygon(arrow, QPen(QColor("#69b9e7")), QBrush(QColor("#69b9e7"))).setZValue(2)
            label = str(edge.get("condition", ""))
            text = self.scene.addSimpleText(label)
            text.setBrush(QBrush(QColor("#d9e7f2")))
            text.setFont(QFont("Segoe UI", 8))
            text.setPos(bend - min(120, len(label) * 2.5), (start.y() + end.y()) / 2 - 20)
            text.setZValue(3)
        for mission in missions:
            pos = positions[mission["id"]]
            card = self.scene.addRect(QRectF(pos.x(), pos.y(), NODE_W, NODE_H),
                QPen(QColor("#477fa5"), 1.5), QBrush(QColor("#202d39")))
            card.setZValue(5)
            title = self.scene.addSimpleText(mission.get("name", "Untitled Mission"))
            title.setBrush(QBrush(QColor("#f2f6fa")))
            title.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            title.setPos(pos.x() + 13, pos.y() + 12)
            title.setZValue(6)
            status = self.scene.addSimpleText(f'{mission.get("id", "")}  •  {mission.get("status", "Planned")}')
            status.setBrush(QBrush(QColor("#8fc7e8")))
            status.setFont(QFont("Segoe UI", 8))
            status.setPos(pos.x() + 13, pos.y() + 43)
            status.setZValue(6)
            path_text = mission.get("mission_file", "")
            detail = "Mission design linked" if path_text else "No mission design linked"
            footer = self.scene.addSimpleText(detail)
            footer.setBrush(QBrush(QColor("#aab8c5")))
            footer.setFont(QFont("Segoe UI", 8))
            footer.setPos(pos.x() + 13, pos.y() + 68)
            footer.setZValue(6)
        if not missions:
            item = self.scene.addSimpleText("No missions yet — add missions in the Campaign Editor.")
            item.setBrush(QBrush(QColor("#dce6ee")))
            item.setFont(QFont("Segoe UI", 12))
            item.setPos(40, 40)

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
            QMessageBox.information(self, "Flowchart exported", "Saved: " + path)
        except (OSError, RuntimeError) as exc:
            QMessageBox.critical(self, "Export failed", str(exc))
