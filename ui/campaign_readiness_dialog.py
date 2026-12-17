"""Campaign-wide readiness dashboard; all linked mission data is read-only."""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QAbstractItemView, QFileDialog, QMessageBox
)
from modules.campaign_readiness import build_campaign_readiness_report, export_campaign_readiness_csv


class CampaignReadinessDialog(QDialog):
    def __init__(self, campaign, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Campaign Readiness Dashboard")
        self.resize(1180, 700)
        self.report = build_campaign_readiness_report(campaign)
        root = QVBoxLayout(self)
        heading = QLabel("CAMPAIGN READINESS  •  MAP HEALTH & OBJECTIVE PROGRESS")
        heading.setObjectName("SectionTitle")
        root.addWidget(heading)
        metrics = QHBoxLayout()
        values = [
            ("Missions", self.report["mission_count"]),
            ("Map ready", self.report["map_ready_count"]),
            ("Blocked", self.report["blocked_count"]),
            ("Unlinked", self.report["unlinked_count"]),
            ("Branches", self.report["branch_count"]),
            ("Objectives done", f'{self.report["completed_objectives"]}/{self.report["total_objectives"]}'),
            ("Objective progress", f'{self.report["objective_percent"]}%'),
        ]
        for label, value in values:
            item = QLabel(f"<b>{label}</b><br>{value}")
            item.setObjectName("Panel")
            item.setWordWrap(True)
            metrics.addWidget(item, 1)
        root.addLayout(metrics)
        self.table = QTableWidget(len(self.report["rows"]), 10)
        self.table.setHorizontalHeaderLabels([
            "ID", "Mission", "Campaign Status", "Map Status", "Readiness",
            "Objectives", "Ready", "Done", "Progress", "Zones / Links"
        ])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        for index, row in enumerate(self.report["rows"]):
            values = [
                row["mission_id"], row["mission"], row["campaign_status"], row["map_status"],
                row["readiness"], row["objectives"], row["objectives_ready"],
                row["objectives_done"], f'{row["objective_percent"]}%',
                f'{row["zones"]} / {row["connections"]}'
            ]
            for column, value in enumerate(values):
                cell = QTableWidgetItem(str(value))
                cell.setToolTip(row["details"] + ("\n" + row["path"] if row["path"] else ""))
                self.table.setItem(index, column, cell)
        root.addWidget(self.table, 1)
        self.detail = QLabel("Select a mission to see its review notes.")
        self.detail.setWordWrap(True)
        self.detail.setObjectName("MetricNote")
        root.addWidget(self.detail)
        self.table.itemSelectionChanged.connect(self._show_details)
        actions = QHBoxLayout()
        export = QPushButton("Export Readiness CSV…")
        export.clicked.connect(self._export)
        close = QPushButton("Close")
        close.clicked.connect(self.accept)
        actions.addWidget(export)
        actions.addStretch(1)
        actions.addWidget(close)
        root.addLayout(actions)
        if self.report["rows"]:
            self.table.selectRow(0)
        else:
            self.detail.setText("This campaign has no missions yet.")

    def _show_details(self):
        index = self.table.currentRow()
        if index < 0 or index >= len(self.report["rows"]):
            return
        row = self.report["rows"][index]
        self.detail.setText(
            f'{row["mission"]}: {row["readiness"]}. '
            f'Objective status: {row["objectives_done"]} done, '
            f'{row["objectives_ready"]} ready or done, of {row["objectives"]}. '
            f'Map: {row["map_status"]}. {row["details"]}'
        )

    def _export(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Export campaign readiness", "campaign_readiness.csv", "CSV files (*.csv)"
        )
        if not path:
            return
        if not path.lower().endswith(".csv"):
            path += ".csv"
        try:
            export_campaign_readiness_csv(self.report, path)
            QMessageBox.information(self, "Report exported", path)
        except OSError as exc:
            QMessageBox.critical(self, "Export failed", str(exc))
