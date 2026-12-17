from modules.mission_map import new_map, add_zone, add_connection, validate_map, save_map, load_map, export_map_svg

def sample():
    data = new_map("Test Mission")
    a = add_zone(data, "Insertion", "Start", 80, 90)
    b = add_zone(data, "Relay Site", "Objective", 360, 180)
    add_connection(data, a, b, "route planned")
    return data

def test_zone_and_connection_creation():
    data = sample()
    assert len(data["zones"]) == 2
    assert len(data["connections"]) == 1
    assert validate_map(data) == []

def test_round_trip(tmp_path):
    path = tmp_path / "map.json"
    save_map(sample(), path)
    assert load_map(path)["title"] == "Test Mission"

def test_reject_duplicate_zone_and_invalid_connection():
    data = sample()
    import pytest
    with pytest.raises(ValueError):
        add_zone(data, "insertion")
    with pytest.raises(ValueError):
        add_connection(data, "missing", data["zones"][0]["id"])

def test_validation_rejects_bad_reference():
    data = sample()
    data["connections"][0]["to"] = "missing"
    assert any("missing" in issue.lower() for issue in validate_map(data))

def test_svg_export(tmp_path):
    path = tmp_path / "map.svg"
    export_map_svg(sample(), path)
    text = path.read_text(encoding="utf-8")
    assert "<svg" in text and "Insertion" in text and "Relay Site" in text

from modules.mission_map import add_objective, create_template, export_objectives_csv, export_mission_brief

def test_objective_roundtrip_and_zone_reference(tmp_path):
    data = sample()
    oid = add_objective(data, "Document the primary goal", "Primary", "High", "Ready", data["zones"][1]["id"])
    assert oid == "O1"
    path = tmp_path / "objectives.csv"
    export_objectives_csv(data, path)
    assert "Document the primary goal" in path.read_text(encoding="utf-8-sig")
    brief = tmp_path / "brief.md"
    export_mission_brief(data, brief)
    assert "Document the primary goal" in brief.read_text(encoding="utf-8")

def test_objective_rejects_missing_zone():
    import pytest
    data = sample()
    with pytest.raises(ValueError):
        add_objective(data, "Invalid reference", zone_id="missing")

def test_templates_are_valid():
    for name in ("Linear", "Branching", "Exploration"):
        data = create_template(name)
        assert validate_map(data) == []
        assert len(data["zones"]) >= 3
