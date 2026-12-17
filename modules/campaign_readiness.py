"""Read-only campaign readiness and objective progress calculations."""
from modules.campaign_map_report import build_campaign_map_report


def build_campaign_readiness_report(campaign):
    """Summarize linked map health and objective progress for each mission."""
    map_rows = build_campaign_map_report(campaign)
    missions = campaign.get("missions", [])
    rows = []
    total_objectives = 0
    completed_objectives = 0
    for mission, map_row in zip(missions, map_rows):
        data = None
        if map_row["map_status"] == "Ready":
            from modules.mission_map import load_map
            try:
                data = load_map(map_row["path"])
            except (OSError, ValueError, TypeError):
                data = None
        objectives = data.get("objectives", []) if data else []
        count = len(objectives)
        done = sum(item.get("status") == "Done" for item in objectives)
        ready_or_done = sum(item.get("status") in ("Ready", "Done") for item in objectives)
        total_objectives += count
        completed_objectives += done
        if map_row["map_status"] in ("Missing", "Invalid"):
            readiness = "Blocked"
        elif map_row["map_status"] == "Not linked":
            readiness = "No map linked"
        elif count and ready_or_done < count:
            readiness = "In progress"
        else:
            readiness = "Map ready"
        rows.append({
            "mission_id": mission.get("id", ""),
            "mission": mission.get("name", ""),
            "campaign_status": mission.get("status", ""),
            "map_status": map_row["map_status"],
            "readiness": readiness,
            "objectives": count,
            "objectives_ready": ready_or_done,
            "objectives_done": done,
            "objective_percent": round((done / count) * 100) if count else 0,
            "zones": map_row["zones"],
            "connections": map_row["connections"],
            "path": map_row["path"],
            "details": map_row["details"],
        })
    return {
        "mission_count": len(missions),
        "branch_count": len(campaign.get("links", [])),
        "map_ready_count": sum(row["map_status"] == "Ready" for row in rows),
        "blocked_count": sum(row["readiness"] == "Blocked" for row in rows),
        "unlinked_count": sum(row["readiness"] == "No map linked" for row in rows),
        "total_objectives": total_objectives,
        "completed_objectives": completed_objectives,
        "objective_percent": round((completed_objectives / total_objectives) * 100) if total_objectives else 0,
        "rows": rows,
    }


def export_campaign_readiness_csv(report, destination):
    import csv
    from pathlib import Path
    path = Path(destination).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["mission_id", "mission", "campaign_status", "map_status", "readiness",
              "objectives", "objectives_ready", "objectives_done", "objective_percent",
              "zones", "connections", "path", "details"]
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows({key: row.get(key, "") for key in fields} for row in report.get("rows", []))
    return str(path)
