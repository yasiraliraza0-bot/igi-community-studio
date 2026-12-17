"""Lightweight standalone 3D scene editor for community-created maps.

This editor stores its own JSON scene format. It does not claim to read or write
proprietary Project IGI 2 level files.
"""
import json
import math
from pathlib import Path

from PySide6.QtCore import Qt, QPoint, Signal
from PySide6.QtGui import QColor, QPainter, QPen, QBrush, QPolygonF, QAction
from PySide6.QtWidgets import (
    QDialog, QWidget, QHBoxLayout, QVBoxLayout, QSplitter, QTreeWidget,
    QTreeWidgetItem, QLabel, QPushButton, QToolBar, QFileDialog, QMessageBox,
    QFormLayout, QDoubleSpinBox, QLineEdit, QComboBox, QGroupBox
)


def _default_scene():
    return {
        "format": "igi-community-scene",
        "version": 1,
        "objects": [
            {"id": "ground", "name": "Ground", "type": "plane",
             "position": [0.0, -0.15, 0.0], "rotation": [0.0, 0.0, 0.0],
             "scale": [12.0, 0.2, 12.0], "color": "#59624b"},
            {"id": "block-1", "name": "Block 01", "type": "box",
             "position": [0.0, 0.8, 0.0], "rotation": [0.0, 0.0, 0.0],
             "scale": [1.5, 1.6, 1.5], "color": "#9a9a82"},
            {"id": "block-2", "name": "Block 02", "type": "box",
             "position": [3.0, 0.5, -2.0], "rotation": [0.0, 25.0, 0.0],
             "scale": [2.0, 1.0, 1.0], "color": "#827f6b"},
        ],
    }


class SceneViewport(QWidget):
    selection_changed = Signal(str)
    object_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(420, 320)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.objects = []
        self.selected_id = ""
        self.yaw = 42.0
        self.pitch = 28.0
        self.distance = 18.0
        self.target = [0.0, 0.0, 0.0]
        self.last_mouse = QPoint()
        self.drag_mode = ""
        self._projected = []

    def set_scene(self, objects):
        self.objects = objects
        self.update()

    def _rotate(self, point):
        x, y, z = point
        a = math.radians(self.yaw)
        b = math.radians(self.pitch)
        x1 = x * math.cos(a) - z * math.sin(a)
        z1 = x * math.sin(a) + z * math.cos(a)
        y2 = y * math.cos(b) - z1 * math.sin(b)
        z2 = y * math.sin(b) + z1 * math.cos(b)
        return x1, y2, z2

    def _project(self, point):
        x, y, z = self._rotate((
            point[0] - self.target[0],
            point[1] - self.target[1],
            point[2] - self.target[2],
        ))
        depth = z + self.distance
        if depth < 0.2:
            depth = 0.2
        focal = min(self.width(), self.height()) * 0.9
        return QPoint(
            int(self.width() * 0.5 + x * focal / depth),
            int(self.height() * 0.52 - y * focal / depth),
        ), depth

    def _vertices(self, obj):
        sx, sy, sz = obj["scale"]
        if obj.get("type") == "mesh":
            points = obj.get("mesh_vertices", [])
        else:
            if obj["type"] == "plane":
                sx, sy, sz = sx, max(sy, 0.03), sz
            points = [
                (-.5,-.5,-.5),(.5,-.5,-.5),(.5,.5,-.5),(-.5,.5,-.5),
                (-.5,-.5,.5),(.5,-.5,.5),(.5,.5,.5),(-.5,.5,.5),
            ]
        rx, ry, rz = [math.radians(v) for v in obj["rotation"]]
        result = []
        for x, y, z in points:
            x, y, z = x*sx, y*sy, z*sz
            y, z = y*math.cos(rx)-z*math.sin(rx), y*math.sin(rx)+z*math.cos(rx)
            x, z = x*math.cos(ry)+z*math.sin(ry), -x*math.sin(ry)+z*math.cos(ry)
            x, y = x*math.cos(rz)-y*math.sin(rz), x*math.sin(rz)+y*math.cos(rz)
            result.append((x+obj["position"][0], y+obj["position"][1], z+obj["position"][2]))
        return result

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.fillRect(self.rect(), QColor("#171b17"))
        painter.setPen(QPen(QColor("#30382e"), 1))
        for i in range(-20, 21):
            p1, _ = self._project((i, 0, -20))
            p2, _ = self._project((i, 0, 20))
            p3, _ = self._project((-20, 0, i))
            p4, _ = self._project((20, 0, i))
            painter.drawLine(p1, p2)
            painter.drawLine(p3, p4)
        cube_faces = [(0,1,2,3),(4,5,6,7),(0,1,5,4),(2,3,7,6),(1,2,6,5),(0,3,7,4)]
        self._projected = []
        draw_items = []
        for obj in self.objects:
            verts = self._vertices(obj)
            projected = [self._project(v) for v in verts]
            center, depth = self._project(obj["position"])
            self._projected.append((obj["id"], center, depth))
            color = QColor(obj.get("color", "#929783"))
            faces = obj.get("mesh_faces", []) if obj.get("type") == "mesh" else cube_faces
            for face in faces:
                if len(face) < 3 or any(index < 0 or index >= len(projected) for index in face):
                    continue
                pts = [projected[index][0] for index in face]
                avg_depth = sum(projected[index][1] for index in face) / len(face)
                draw_items.append((avg_depth, obj, pts, color))
        for _depth, obj, pts, color in sorted(draw_items, reverse=True, key=lambda item: item[0]):
            selected = obj["id"] == self.selected_id
            painter.setPen(QPen(QColor("#e1c27a") if selected else QColor("#242a22"),
                                2 if selected else 1))
            shade = QColor(color)
            if not selected:
                shade = shade.darker(115)
            painter.setBrush(QBrush(shade))
            painter.drawPolygon(QPolygonF(pts))
        painter.setPen(QPen(QColor("#a3b18a"), 1))
        painter.drawText(12, 22, "3D SCENE  /  LEFT: SELECT   RIGHT: ORBIT   MIDDLE: PAN   WHEEL: ZOOM")
        painter.drawText(12, self.height()-12, f"OBJECTS {len(self.objects):03d}   CAMERA DIST {self.distance:.1f}")
        painter.end()

    def mousePressEvent(self, event):
        self.last_mouse = event.position().toPoint()
        if event.button() == Qt.MouseButton.RightButton:
            self.drag_mode = "orbit"
        elif event.button() == Qt.MouseButton.MiddleButton:
            self.drag_mode = "pan"
        elif event.button() == Qt.MouseButton.LeftButton:
            pos = event.position().toPoint()
            nearest = None
            best = 22
            for object_id, center, _depth in self._projected:
                distance = (center-pos).manhattanLength()
                if distance < best:
                    best, nearest = distance, object_id
            if nearest:
                self.selected_id = nearest
                self.selection_changed.emit(nearest)
                self.update()
        self.setFocus()

    def mouseMoveEvent(self, event):
        current = event.position().toPoint()
        delta = current - self.last_mouse
        if self.drag_mode == "orbit":
            self.yaw += delta.x() * 0.55
            self.pitch = max(-80.0, min(80.0, self.pitch + delta.y() * 0.45))
            self.update()
        elif self.drag_mode == "pan":
            factor = self.distance / max(200, self.width())
            self.target[0] -= delta.x() * factor
            self.target[1] += delta.y() * factor
            self.update()
        self.last_mouse = current

    def mouseReleaseEvent(self, event):
        self.drag_mode = ""

    def wheelEvent(self, event):
        self.distance = max(3.0, min(100.0, self.distance - event.angleDelta().y() / 120 * 1.4))
        self.update()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Delete and self.selected_id:
            self.parent().delete_selected()
        elif event.key() == Qt.Key.Key_D and event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            self.parent().duplicate_selected()
        else:
            super().keyPressEvent(event)


class SceneEditorDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("IGI Community Studio — 3D Scene Editor")
        self.resize(1320, 820)
        self.setMinimumSize(980, 620)
        self.scene = _default_scene()
        self.current_path = None
        self._build_ui()
        self._refresh_tree()
        self._select_object(self.scene["objects"][1]["id"])

    def _build_ui(self):
        root = QVBoxLayout(self)
        toolbar = QToolBar()
        for label, callback in [
            ("New Scene", self.new_scene), ("Open…", self.open_scene),
            ("Save", self.save_scene), ("Save As…", self.save_scene_as),
            ("Add Box", lambda: self.add_object("box")),
            ("Add Plane", lambda: self.add_object("plane")),
            ("Import Scenery OBJ…", self.import_scenery_obj),
            ("Duplicate", self.duplicate_selected), ("Delete", self.delete_selected),
        ]:
            action = QAction(label, self)
            action.triggered.connect(callback)
            toolbar.addAction(action)
        root.addWidget(toolbar)

        split = QSplitter(Qt.Orientation.Horizontal)
        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.addWidget(QLabel("SCENE HIERARCHY"))
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.currentItemChanged.connect(self._tree_selection_changed)
        left_layout.addWidget(self.tree, 1)
        left.setMinimumWidth(190)
        split.addWidget(left)

        center = QWidget()
        center_layout = QVBoxLayout(center)
        self.viewport = SceneViewport(self)
        self.viewport.set_scene(self.scene["objects"])
        self.viewport.selection_changed.connect(self._select_object)
        center_layout.addWidget(self.viewport, 1)
        help_line = QLabel("Drag with right mouse to orbit • middle mouse to pan • wheel to zoom • Ctrl+D duplicate • Delete remove")
        help_line.setWordWrap(True)
        center_layout.addWidget(help_line)
        split.addWidget(center)

        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.addWidget(QLabel("OBJECT PROPERTIES"))
        self.name_edit = QLineEdit()
        self.type_label = QLabel("—")
        form = QFormLayout()
        form.addRow("Name", self.name_edit)
        form.addRow("Type", self.type_label)
        self.fields = {}
        for group, axes in [("Position", "XYZ"), ("Rotation", "XYZ"), ("Scale", "XYZ")]:
            box = QGroupBox(group.upper())
            box_form = QFormLayout(box)
            for axis in axes:
                spin = QDoubleSpinBox()
                spin.setRange(-10000.0, 10000.0)
                spin.setDecimals(3)
                spin.setSingleStep(0.1 if group != "Rotation" else 5.0)
                self.fields[group.lower()+axis.lower()] = spin
                box_form.addRow(axis, spin)
                spin.valueChanged.connect(self._property_changed)
            right_layout.addWidget(box)
        self.name_edit.editingFinished.connect(self._property_changed)
        right_layout.insertLayout(1, form)
        right_layout.addStretch(1)
        right.setMinimumWidth(230)
        split.addWidget(right)
        split.setSizes([210, 820, 280])
        root.addWidget(split, 1)
        self.status = QLabel("Scenery scene workspace • OBJ imports are embedded • Native IGI 2 map files are not written")
        root.addWidget(self.status)

    def _refresh_tree(self):
        self.tree.blockSignals(True)
        self.tree.clear()
        for obj in self.scene["objects"]:
            item = QTreeWidgetItem([obj["name"]])
            item.setData(0, Qt.ItemDataRole.UserRole, obj["id"])
            self.tree.addTopLevelItem(item)
        self.tree.blockSignals(False)
        self.viewport.set_scene(self.scene["objects"])

    def _selected(self):
        return next((obj for obj in self.scene["objects"] if obj["id"] == self.viewport.selected_id), None)

    def _select_object(self, object_id):
        obj = next((item for item in self.scene["objects"] if item["id"] == object_id), None)
        if not obj:
            return
        self.viewport.selected_id = object_id
        self.tree.blockSignals(True)
        for index in range(self.tree.topLevelItemCount()):
            item = self.tree.topLevelItem(index)
            if item.data(0, Qt.ItemDataRole.UserRole) == object_id:
                self.tree.setCurrentItem(item)
                break
        self.tree.blockSignals(False)
        self.name_edit.setText(obj["name"])
        self.type_label.setText(obj["type"].upper())
        for group, key in [("position", "position"), ("rotation", "rotation"), ("scale", "scale")]:
            for index, axis in enumerate("xyz"):
                spin = self.fields[group+axis]
                spin.blockSignals(True)
                spin.setValue(float(obj[key][index]))
                spin.blockSignals(False)
        self.viewport.update()

    def _tree_selection_changed(self, current, _previous):
        if current:
            self._select_object(current.data(0, Qt.ItemDataRole.UserRole))

    def _property_changed(self, *_):
        obj = self._selected()
        if not obj:
            return
        obj["name"] = self.name_edit.text().strip() or "Object"
        for group, key in [("position", "position"), ("rotation", "rotation"), ("scale", "scale")]:
            obj[key] = [self.fields[group+axis].value() for axis in "xyz"]
        self._refresh_tree()
        self._select_object(obj["id"])


    def import_scenery_obj(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Import converted environment/scenery OBJ", "",
            "Wavefront OBJ (*.obj)"
        )
        if not path:
            return
        try:
            vertices = []
            faces = []
            with Path(path).open("r", encoding="utf-8", errors="replace") as stream:
                for line_number, raw in enumerate(stream, 1):
                    line = raw.strip()
                    if not line or line.startswith("#"):
                        continue
                    parts = line.split()
                    if parts[0] == "v" and len(parts) >= 4:
                        vertex = [float(parts[1]), float(parts[2]), float(parts[3])]
                        if not all(math.isfinite(value) for value in vertex):
                            raise ValueError(f"Non-finite vertex at line {line_number}")
                        vertices.append(vertex)
                        if len(vertices) > 100000:
                            raise ValueError("OBJ exceeds the 100,000 vertex safety limit.")
                    elif parts[0] == "f" and len(parts) >= 4:
                        face = []
                        for token in parts[1:]:
                            raw_index = int(token.split("/", 1)[0])
                            index = raw_index - 1 if raw_index > 0 else len(vertices) + raw_index
                            if index < 0 or index >= len(vertices):
                                raise ValueError(f"Invalid face index at line {line_number}")
                            face.append(index)
                        for i in range(1, len(face) - 1):
                            faces.append([face[0], face[i], face[i + 1]])
                        if len(faces) > 100000:
                            raise ValueError("OBJ exceeds the 100,000 face safety limit.")
            if not vertices or not faces:
                raise ValueError("OBJ contains no usable vertex/face geometry.")
            mins = [min(v[axis] for v in vertices) for axis in range(3)]
            maxs = [max(v[axis] for v in vertices) for axis in range(3)]
            center = [(mins[i] + maxs[i]) * 0.5 for i in range(3)]
            extent = max(maxs[i] - mins[i] for i in range(3)) or 1.0
            normalized = [[(v[i] - center[i]) / extent * 4.0 for i in range(3)] for v in vertices]
            stem = Path(path).stem
            object_id = "mesh-" + str(len(self.scene["objects"]) + 1)
            existing = {obj["id"] for obj in self.scene["objects"]}
            suffix = 1
            while object_id in existing:
                suffix += 1
                object_id = f"mesh-{suffix}"
            obj = {
                "id": object_id, "name": stem, "type": "mesh",
                "position": [0.0, 0.0, 0.0],
                "rotation": [0.0, 0.0, 0.0],
                "scale": [1.0, 1.0, 1.0],
                "color": "#9a9a82",
                "mesh_vertices": normalized, "mesh_faces": faces,
                "source_name": Path(path).name,
            }
            self.scene["objects"].append(obj)
            self._refresh_tree()
            self._select_object(object_id)
            self.status.setText(f"Imported scenery mesh: {stem} • {len(vertices):,} vertices • {len(faces):,} triangles")
        except (OSError, ValueError, TypeError) as exc:
            QMessageBox.critical(self, "OBJ import failed", str(exc))

    def add_object(self, kind):
        index = len(self.scene["objects"]) + 1
        existing_ids = {item["id"] for item in self.scene["objects"]}
        while f"{kind}-{index}" in existing_ids:
            index += 1
        obj = {"id": f"{kind}-{index}", "name": f"{kind.title()} {index:02d}",
               "type": kind, "position": [0.0, 0.5, 0.0],
               "rotation": [0.0, 0.0, 0.0], "scale": [1.0, 1.0, 1.0],
               "color": "#929783" if kind == "box" else "#59624b"}
        self.scene["objects"].append(obj)
        self._refresh_tree()
        self._select_object(obj["id"])
        self.status.setText(f"Added {obj['name']}")

    def duplicate_selected(self):
        obj = self._selected()
        if not obj:
            return
        clone = json.loads(json.dumps(obj))
        index = len(self.scene["objects"]) + 1
        existing_ids = {item["id"] for item in self.scene["objects"]}
        while f"{obj['type']}-{index}" in existing_ids:
            index += 1
        clone["id"] = f"{obj['type']}-{index}"
        clone["name"] = obj["name"] + " Copy"
        clone["position"][0] += 1.5
        self.scene["objects"].append(clone)
        self._refresh_tree()
        self._select_object(clone["id"])

    def delete_selected(self):
        obj = self._selected()
        if not obj:
            return
        self.scene["objects"] = [item for item in self.scene["objects"] if item["id"] != obj["id"]]
        self._refresh_tree()
        self.viewport.selected_id = ""
        if self.scene["objects"]:
            self._select_object(self.scene["objects"][0]["id"])

    def new_scene(self):
        answer = QMessageBox.question(self, "New scene", "Discard the current unsaved scene and create a new one?")
        if answer != QMessageBox.StandardButton.Yes:
            return
        self.scene = {"format": "igi-community-scene", "version": 1, "objects": []}
        self.current_path = None
        self._refresh_tree()

    def open_scene(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open scene", "", "IGI Community Scene (*.igiscene *.json)")
        if not path:
            return
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            if data.get("format") != "igi-community-scene" or not isinstance(data.get("objects"), list):
                raise ValueError("This file is not a supported IGI Community scene.")
            for obj in data["objects"]:
                for key in ("id", "name", "type", "position", "rotation", "scale", "color"):
                    if key not in obj:
                        raise ValueError(f"Object is missing required field: {key}")
                if obj["type"] not in ("box", "plane", "mesh"):
                    raise ValueError(f"Unsupported object type: {obj['type']}")
                if obj["type"] == "mesh":
                    vertices = obj.get("mesh_vertices")
                    faces = obj.get("mesh_faces")
                    if not isinstance(vertices, list) or not isinstance(faces, list) or len(vertices) > 100000 or len(faces) > 100000:
                        raise ValueError(f"Invalid or oversized mesh data for {obj['name']}")
                    if any(not isinstance(v, list) or len(v) != 3 or not all(math.isfinite(float(n)) for n in v) for v in vertices):
                        raise ValueError(f"Invalid mesh vertex data for {obj['name']}")
                    if any(not isinstance(face, list) or len(face) < 3 or any(not isinstance(i, int) or i < 0 or i >= len(vertices) for i in face) for face in faces):
                        raise ValueError(f"Invalid mesh face data for {obj['name']}")
                for key in ("position", "rotation", "scale"):
                    if len(obj[key]) != 3 or not all(math.isfinite(float(v)) for v in obj[key]):
                        raise ValueError(f"Invalid {key} for {obj['name']}")
            self.scene = data
            self.current_path = Path(path)
            self._refresh_tree()
            if self.scene["objects"]:
                self._select_object(self.scene["objects"][0]["id"])
            self.status.setText(f"Opened {path}")
        except (OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
            QMessageBox.critical(self, "Could not open scene", str(exc))

    def save_scene(self):
        if not self.current_path:
            self.save_scene_as()
            return
        self._write_scene(self.current_path)

    def save_scene_as(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save scene", "untitled.igiscene", "IGI Community Scene (*.igiscene)")
        if not path:
            return
        target = Path(path)
        if target.suffix.lower() != ".igiscene":
            target = target.with_suffix(".igiscene")
        self._write_scene(target)

    def _write_scene(self, path):
        try:
            path.write_text(json.dumps(self.scene, indent=2), encoding="utf-8")
            self.current_path = path
            self.status.setText(f"Saved {path}")
        except OSError as exc:
            QMessageBox.critical(self, "Save failed", str(exc))
