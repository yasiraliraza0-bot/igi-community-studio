"""Read-only campaign-wide overview of linked mission maps."""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QAbstractItemView, QFileDialog, QMessageBox,
    QPlainTextEdit
)
from modules.campaign_map_report import build_campaign_map_report, export_campaign_map_report


class CampaignMapOverviewDialog(QDialog):
    def __init__(self, campaign, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Campaign Mission Map Overview")
        self.resize(1120, 680)
        self.rows = build_campaign_map_report(campaign)
        root = QVBoxLayout(self)

        ready = sum(row["map_status"] == "Ready" for row in self.rows)
        missing = sum(row["map_status"] == "Missing" for row in self.rows)
        invalid = sum(row["map_status"] == "Invalid" for row in self.rows)
        unlinked = sum(row["map_status"] == "Not linked" for row in self.rows)
        heading = QLabel(
            f"MISSION MAP AUDIT  •  {len(self.rows)} missions  •  "
            f"{ready} ready  •  {missing} missing  •  {invalid} invalid  •  {unlinked} unlinked"
        )
        heading.setObjectName("SectionTitle")
        root.addWidget(heading)

        self.table = QTableWidget(len(self.rows), 8)
        self.table.setHorizontalHeaderLabels([
            "ID", "Mission", "Campaign Status", "Map Status",
            "Map Title", "Zones", "Objectives", "Connections"
        ])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        for index, row in enumerate(self.rows):
            values = [row["mission_id"], row["mission"], row["campaign_status"],
                      row["map_status"], row["map_title"], row["zones"],
                      row["objectives"], row["connections"]]
            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setToolTip(row["details"] + ("\n" + row["path"] if row["path"] else ""))
                self.table.setItem(index, column, item)
        self.table.itemSelectionChanged.connect(self._show_details)
        root.addWidget(self.table, 1)

        self.details = QPlainTextEdit()
        self.details.setReadOnly(True)
        self.details.setMaximumHeight(120)
        self.details.setPlaceholderText("Select a mission to see its linked file and validation details.")
        root.addWidget(self.details)

        actions = QHBoxLayout()
        export = QPushButton("Export CSV…")
        export.clicked.connect(self._export)
        close = QPushButton("Close")
        close.clicked.connect(self.accept)
        actions.addWidget(export)
        actions.addStretch(1)
        actions.addWidget(close)
        root.addLayout(actions)
        if self.rows:
            self.table.selectRow(0)

    def _show_details(self):
        row_index = self.table.currentRow()
        if row_index < 0 or row_index >= len(self.rows):
            self.details.clear()
            return
        row = self.rows[row_index]
        self.details.setPlainText(
            f'{row["mission"]} ({row["mission_id"]})\n'
            f'Map status: {row["map_status"]}\n'
            f'File: {row["path"] or "(not linked)"}\n\n{row["details"]}'
        )

    def _export(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Export campaign map report", "campaign_map_audit.csv", "CSV files (*.csv)"
        )
        if not path:
            return
        if not path.lower().endswith(".csv"):
            path += ".csv"
        try:
            export_campaign_map_report(self.rows, path)
            QMessageBox.information(self, "Report exported", path)
        except OSError as exc:
            QMessageBox.critical(self, "Export failed", str(exc))
