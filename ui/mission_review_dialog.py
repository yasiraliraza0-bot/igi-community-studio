"""Mission QA review board for recording manual test results."""
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QPushButton,
    QLineEdit, QTextEdit, QComboBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QFileDialog, QMessageBox
)
from modules import mission_review as review


class MissionReviewDialog(QDialog):
    def __init__(self, mission_name, review_path=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Mission QA Review Board")
        self.resize(1050, 720)
        self.data = review.new_review(mission_name)
        self.current_path = Path(review_path).expanduser() if review_path else None
        if self.current_path and self.current_path.is_file():
            self.data = review.load_review(self.current_path)
        root = QVBoxLayout(self)
        heading = QLabel("MISSION QA REVIEW BOARD  •  MANUAL TEST RECORDS")
        heading.setObjectName("SectionTitle")
        root.addWidget(heading)
        self.mission_label = QLabel("MISSION: " + self.data["mission"])
        self.mission_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        root.addWidget(self.mission_label)
        self.summary = QLabel()
        self.summary.setObjectName("MetricNote")
        root.addWidget(self.summary)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "Test case", "Category", "Severity", "Status"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        root.addWidget(self.table, 1)
        form = QFormLayout()
        self.case_title = QLineEdit()
        self.category = QComboBox(); self.category.addItems(review.CATEGORIES)
        self.severity = QComboBox(); self.severity.addItems(review.SEVERITIES)
        self.status = QComboBox(); self.status.addItems(review.STATUSES)
        self.expected = QTextEdit(); self.expected.setMaximumHeight(58)
        self.observed = QTextEdit(); self.observed.setMaximumHeight(58)
        self.notes = QTextEdit(); self.notes.setMaximumHeight(58)
        form.addRow("Test case", self.case_title)
        form.addRow("Category / severity / status", self._combo_row())
        form.addRow("Expected result", self.expected)
        form.addRow("Observed result", self.observed)
        form.addRow("Notes / issue reference", self.notes)
        root.addLayout(form)
        edit = QHBoxLayout()
        for label, fn in (("New Case", self.new_case), ("Add Case", self.add_case),
                          ("Update Selected", self.update_case), ("Delete Selected", self.delete_case)):
            button = QPushButton(label); button.clicked.connect(fn); edit.addWidget(button)
        root.addLayout(edit)
        actions = QHBoxLayout()
        save = QPushButton("Save Review JSON…"); save.clicked.connect(self.save)
        export = QPushButton("Export CSV…"); export.clicked.connect(self.export_csv)
        actions.addWidget(save); actions.addWidget(export); actions.addStretch(1)
        close = QPushButton("Close"); close.clicked.connect(self.accept); actions.addWidget(close)
        root.addLayout(actions)
        self.table.itemSelectionChanged.connect(self.select_case)
        self._refresh()

    def _combo_row(self):
        row = QHBoxLayout()
        row.addWidget(self.category); row.addWidget(self.severity); row.addWidget(self.status)
        from PySide6.QtWidgets import QWidget
        widget = QWidget(); widget.setLayout(row)
        return widget

    def _selected(self):
        row = self.table.currentRow()
        return self.table.item(row, 0).text() if row >= 0 and self.table.item(row, 0) else None

    def _refresh(self, selected=None):
        self.table.setRowCount(0)
        for case in self.data["cases"]:
            row = self.table.rowCount(); self.table.insertRow(row)
            for col, key in enumerate(("id", "title", "category", "severity", "status")):
                self.table.setItem(row, col, QTableWidgetItem(case[key]))
            if selected == case["id"]:
                self.table.selectRow(row)
        summary = review.review_summary(self.data)
        self.summary.setText(
            f'{summary["total"]} cases  •  Passed {summary["counts"]["Passed"]}  •  '
            f'Failed {summary["counts"]["Failed"]}  •  Blocked {summary["counts"]["Blocked"]}  •  '
            f'Not run {summary["counts"]["Not Run"]}'
        )

    def _values(self):
        return {"title": self.case_title.text().strip(), "category": self.category.currentText(),
                "severity": self.severity.currentText(), "status": self.status.currentText(),
                "expected": self.expected.toPlainText(), "observed": self.observed.toPlainText(),
                "notes": self.notes.toPlainText()}

    def new_case(self):
        self.table.clearSelection()
        self.case_title.clear(); self.expected.clear(); self.observed.clear(); self.notes.clear()
        self.category.setCurrentIndex(0); self.severity.setCurrentText("Medium")
        self.status.setCurrentText("Not Run")

    def add_case(self):
        try:
            case_id = review.add_case(self.data, **self._values())
            self._refresh(case_id)
        except ValueError as exc:
            QMessageBox.warning(self, "Cannot add test case", str(exc))

    def update_case(self):
        case_id = self._selected()
        if not case_id:
            QMessageBox.information(self, "Select a case", "Choose a review case first."); return
        try:
            review.update_case(self.data, case_id, **self._values())
            self._refresh(case_id)
        except ValueError as exc:
            QMessageBox.warning(self, "Cannot update test case", str(exc))

    def delete_case(self):
        case_id = self._selected()
        if not case_id: return
        answer = QMessageBox.question(self, "Delete review case", "Delete the selected review case?")
        if answer != QMessageBox.StandardButton.Yes: return
        review.remove_case(self.data, case_id)
        self.new_case(); self._refresh()

    def select_case(self):
        case_id = self._selected()
        case = next((c for c in self.data["cases"] if c["id"] == case_id), None)
        if not case: return
        self.case_title.setText(case["title"])
        self.category.setCurrentText(case["category"])
        self.severity.setCurrentText(case["severity"])
        self.status.setCurrentText(case["status"])
        self.expected.setPlainText(case["expected"])
        self.observed.setPlainText(case["observed"])
        self.notes.setPlainText(case["notes"])

    def save(self):
        path = self.current_path
        if path is None:
            selected, _ = QFileDialog.getSaveFileName(
                self, "Save mission review", str(Path.home() / (self.data["mission"].replace(" ", "_") + ".review.json")),
                "JSON files (*.json)"
            )
            if not selected: return
            path = Path(selected)
        try:
            saved = review.save_review(self.data, path)
            self.current_path = Path(saved)
            QMessageBox.information(self, "Review saved", saved)
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Save failed", str(exc))

    def export_csv(self):
        selected, _ = QFileDialog.getSaveFileName(
            self, "Export review cases", str(Path.home() / "mission_review.csv"), "CSV files (*.csv)"
        )
        if not selected: return
        try:
            QMessageBox.information(self, "Export complete", review.export_review_csv(self.data, selected))
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Export failed", str(exc))
