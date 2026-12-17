"""Read-only loading helpers for campaign-linked mission map previews."""
from pathlib import Path
from modules.mission_map import load_map


def build_mission_preview(mission):
    """Return a validated map preview record without changing source files."""
    if not isinstance(mission, dict):
        return {"status": "Invalid", "path": "", "map": None, "message": "Invalid campaign mission entry."}
    raw_path = mission.get("mission_file", "")
    if not isinstance(raw_path, str) or not raw_path.strip():
        return {"status": "Not linked", "path": "", "map": None, "message": "No mission map JSON is linked to this campaign mission."}
    path = Path(raw_path).expanduser()
    if not path.is_file():
        return {"status": "Missing", "path": str(path), "map": None, "message": "The linked mission map file could not be found."}
    try:
        data = load_map(path)
    except (OSError, ValueError, TypeError) as exc:
        return {"status": "Invalid", "path": str(path), "map": None, "message": str(exc)}
    return {"status": "Ready", "path": str(path), "map": data, "message": "Validated mission map loaded read-only."}
