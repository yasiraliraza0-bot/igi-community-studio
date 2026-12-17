"""Read-only summary and validation for mission maps linked to a campaign."""
import csv
from pathlib import Path

from modules.mission_map import load_map


def build_campaign_map_report(campaign):
    """Return one read-only summary row per campaign mission."""
    rows = []
    for mission in campaign.get("missions", []):
        path_text = str(mission.get("mission_file", "")).strip()
        row = {
            "mission_id": mission.get("id", ""),
            "mission": mission.get("name", ""),
            "campaign_status": mission.get("status", ""),
            "path": path_text,
            "map_title": "",
            "zones": 0,
            "objectives": 0,
            "connections": 0,
            "map_status": "Not linked",
            "details": "No mission design JSON linked.",
        }
        if path_text:
            path = Path(path_text).expanduser()
            if not path.is_file():
                row.update(map_status="Missing", details="Linked mission design file was not found.")
            else:
                try:
                    data = load_map(path)
                    row.update(
                        map_title=data.get("title", ""),
                        zones=len(data.get("zones", [])),
                        objectives=len(data.get("objectives", [])),
                        connections=len(data.get("connections", [])),
                        map_status="Ready",
                        details="Mission map loaded and passed its built-in validation.",
                    )
                except (OSError, ValueError, KeyError, TypeError) as exc:
                    row.update(map_status="Invalid", details=str(exc)[:500])
        rows.append(row)
    return rows


def export_campaign_map_report(rows, destination):
    """Export report rows to CSV without changing linked mission files."""
    path = Path(destination).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["mission_id", "mission", "campaign_status", "map_status", "map_title",
              "zones", "objectives", "connections", "path", "details"]
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows({key: row.get(key, "") for key in fields} for row in rows)
    return str(path)
