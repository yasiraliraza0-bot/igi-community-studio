import json

from modules.mission_map import new_map, add_zone, add_connection, add_objective, save_map
from modules.mission_preview import build_mission_preview


def test_preview_loads_valid_map_read_only(tmp_path):
    data = new_map("Test map")
    a = add_zone(data, "Start", "Start", 100, 100)
    b = add_zone(data, "Exit", "Extraction", 350, 240)
    add_connection(data, a, b, "route")
    add_objective(data, "Reach the exit", zone_id=b)
    path = tmp_path / "mission.json"
    save_map(data, path)
    before = path.read_text(encoding="utf-8")

    result = build_mission_preview({"name": "Test mission", "mission_file": str(path)})

    assert result["status"] == "Ready"
    assert result["map"]["title"] == "Test map"
    assert len(result["map"]["zones"]) == 2
    assert len(result["map"]["objectives"]) == 1
    assert path.read_text(encoding="utf-8") == before


def test_preview_reports_unlinked_and_missing():
    assert build_mission_preview({"name": "No link"})["status"] == "Not linked"
    assert build_mission_preview({"name": "Missing", "mission_file": "not-a-real-map.json"})["status"] == "Missing"


def test_preview_reports_invalid_json(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("{broken", encoding="utf-8")
    result = build_mission_preview({"name": "Broken", "mission_file": str(path)})
    assert result["status"] == "Invalid"
    assert result["map"] is None
