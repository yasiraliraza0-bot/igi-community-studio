"""SQLite-backed local history for binary inspections."""
import json
import sqlite3
from pathlib import Path
from datetime import datetime, timezone


def database_path() -> Path:
    base = Path.home() / ".igi_community_studio"
    base.mkdir(parents=True, exist_ok=True)
    return base / "analysis_history.sqlite3"


class AnalysisHistory:
    def __init__(self, path: str | Path | None = None):
        self.path = Path(path) if path else database_path()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS analyses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    analyzed_at TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    file_size INTEGER NOT NULL,
                    sha256 TEXT NOT NULL,
                    signature TEXT NOT NULL,
                    strings_count INTEGER NOT NULL,
                    report_json TEXT NOT NULL
                )
            """)
            db.execute("CREATE INDEX IF NOT EXISTS idx_analyses_sha ON analyses(sha256)")
            db.execute("CREATE INDEX IF NOT EXISTS idx_analyses_path ON analyses(file_path)")

    def _connect(self):
        db = sqlite3.connect(str(self.path))
        db.row_factory = sqlite3.Row
        return db

    def add(self, report: dict) -> int:
        with self._connect() as db:
            cursor = db.execute(
                """INSERT INTO analyses
                (analyzed_at, file_path, file_size, sha256, signature, strings_count, report_json)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    report.get("path", report.get("name", "")),
                    report.get("size", 0),
                    report.get("sha256", ""),
                    report.get("signature", "Unknown"),
                    len(report.get("strings", [])),
                    json.dumps(report),
                ),
            )
            return int(cursor.lastrowid)

    def list(self, query: str = "", limit: int = 500) -> list[dict]:
        pattern = f"%{query}%"
        with self._connect() as db:
            rows = db.execute(
                """SELECT id, analyzed_at, file_path, file_size, sha256, signature,
                          strings_count
                   FROM analyses
                   WHERE file_path LIKE ? OR sha256 LIKE ? OR signature LIKE ?
                   ORDER BY id DESC LIMIT ?""",
                (pattern, pattern, pattern, limit),
            ).fetchall()
        return [dict(row) for row in rows]

    def get_report(self, record_id: int) -> dict | None:
        with self._connect() as db:
            row = db.execute(
                "SELECT report_json FROM analyses WHERE id = ?", (record_id,)
            ).fetchone()
        return json.loads(row["report_json"]) if row else None

    def clear(self) -> None:
        with self._connect() as db:
            db.execute("DELETE FROM analyses")
