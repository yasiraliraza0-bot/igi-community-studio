"""Read-only visual preview of a campaign-linked mission map."""
from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QGraphicsView,
    QGraphicsScene, QGraphicsRectItem, QGraphicsSimpleTextItem, QGraphicsLineItem,
    QTableWidget, QTableWidgetItem, QHeaderView
)
from modules.mission_preview import build_mission_preview


class MissionMapPreviewDialog(QDialog):
    def __init__(self, mission, parent=None):
        super().__init__(parent)
        self.mission = mission
        self.preview = build_mission_preview(mission)
        self.setWindowTitle("Mission Map Preview — " + mission.get("name", "Mission"))
        self.resize(1050, 720)
        root = QVBoxLayout(self)
        heading = QLabel(mission.get("name", "Mission") + "  •  READ-ONLY MAP PREVIEW")
        heading.setObjectName("SectionTitle")
        root.addWidget(heading)
        status = QLabel(self.preview["status"] + "  |  " + self.preview["message"])
        status.setWordWrap(True)
        status.setObjectName("MetricNote")
        root.addWidget(status)
        path_label = QLabel("File: " + (self.preview["path"] or "No linked file"))
        path_label.setWordWrap(True)
        root.addWidget(path_label)
        if self.preview["map"] is not None:
            data = self.preview["map"]
            split = QHBoxLayout()
            self.scene = QGraphicsScene(self)
            self.view = QGraphicsView(self.scene)
            self.view.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            self.view.setBackgroundBrush(QBrush(QColor("#111820")))
            self.view.setMinimumWidth(580)
            self._draw_map(data)
            split.addWidget(self.view, 3)
            side = QVBoxLayout()
            summary = QLabel(
                f'{len(data["zones"])} zones  •  {len(data["connections"])} connections  •  '
                f'{len(data.get("objectives", []))} objectives'
            )
            summary.setWordWrap(True)
            side.addWidget(summary)
            side.addWidget(QLabel("MISSION OBJECTIVES"))
            self.objectives = QTableWidget(0, 3)
            self.objectives.setHorizontalHeaderLabels(["Objective", "Category", "Status"])
            self.objectives.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
            self.objectives.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
            self.objectives.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
            for objective in data.get("objectives", []):
                row = self.objectives.rowCount()
                self.objectives.insertRow(row)
                for col, value in enumerate([objective.get("title", ""), objective.get("category", ""), objective.get("status", "")]):
                    self.objectives.setItem(row, col, QTableWidgetItem(str(value)))
            side.addWidget(self.objectives, 1)
            split.addLayout(side, 2)
            root.addLayout(split, 1)
        else:
            empty = QLabel("A valid linked mission map is not available to preview.")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            root.addWidget(empty, 1)
        close = QPushButton("Close")
        close.clicked.connect(self.accept)
        root.addWidget(close)

    def _draw_map(self, data):
        zones = {zone["id"]: zone for zone in data["zones"]}
        colors = {
            "Start": "#267b68", "Objective": "#246ca5",
            "Extraction": "#986d2d", "Checkpoint": "#6853a0"
        }
        for edge in data["connections"]:
            source, target = zones[edge["from"]], zones[edge["to"]]
            line = QGraphicsLineItem(
                source["x"] + 85, source["y"] + 35,
                target["x"] + 85, target["y"] + 35
            )
            line.setPen(QPen(QColor("#69b9e7"), 2.2))
            self.scene.addItem(line)
            if edge.get("label"):
                label = QGraphicsSimpleTextItem(edge["label"])
                label.setBrush(QBrush(QColor("#c6d9e8")))
                label.setFont(QFont("Segoe UI", 8))
                label.setPos((source["x"] + target["x"]) / 2 + 85,
                             (source["y"] + target["y"]) / 2 + 20)
                self.scene.addItem(label)
        for zone in data["zones"]:
            rect = QGraphicsRectItem(QRectF(zone["x"], zone["y"], 170, 70))
            rect.setBrush(QBrush(QColor(colors.get(zone["type"], "#344a60"))))
            rect.setPen(QPen(QColor("#9bbbd5"), 1.5))
            self.scene.addItem(rect)
            title = QGraphicsSimpleTextItem(zone["name"])
            title.setBrush(QBrush(QColor("#ffffff")))
            title.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            title.setPos(zone["x"] + 10, zone["y"] + 10)
            self.scene.addItem(title)
            kind = QGraphicsSimpleTextItem(zone["type"])
            kind.setBrush(QBrush(QColor("#d6e5f2")))
            kind.setFont(QFont("Segoe UI", 8))
            kind.setPos(zone["x"] + 10, zone["y"] + 38)
            self.scene.addItem(kind)
        bounds = self.scene.itemsBoundingRect().adjusted(-40, -40, 40, 40)
        if bounds.isNull():
            bounds = QRectF(0, 0, 900, 620)
        self.scene.setSceneRect(bounds)
        self.view.fitInView(bounds, Qt.AspectRatioMode.KeepAspectRatio)
