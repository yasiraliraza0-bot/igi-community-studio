from pathlib import Path
import pytest
from modules.mission_designer import build_design, validate_design, save_design, load_design, export_markdown, export_flowchart

def sample():
    return build_design("Operation Northstar", "Cold Front", "Fictional mountain region",
        "A fictional story about recovering a lost research archive.",
        "Arrival\nThe Archive\nExtraction", "Reach the communications hub\nRecover the archive",
        "A new lead appears\nThe team discovers a hidden message")

def test_build_and_validate():
    data = sample()
    assert len(data["missions"]) == 3
    assert validate_design(data) == []

def test_save_and_load_round_trip(tmp_path):
    path = tmp_path / "design.json"
    save_design(sample(), path)
    assert load_design(path)["title"] == "Operation Northstar"

def test_rejects_wrong_format():
    assert validate_design({"format": "other"}) 

def test_export_markdown(tmp_path):
    path = tmp_path / "brief.md"
    export_markdown(sample(), path)
    content = path.read_text(encoding="utf-8")
    assert "# Operation Northstar" in content
    assert "The Archive" in content

def test_mission_limit():
    with pytest.raises(ValueError):
        build_design("Title", "", "", "", "\n".join(str(i) for i in range(51)), "", "")


def test_branching_flow_validation_and_export(tmp_path):
    data = build_design("Operation Northstar", "Cold Front", "", "", 
        "Arrival\\nExtraction\\nAlternate Route", "", "",
        "Arrival | archive secured | Extraction\\nArrival | route blocked | Alternate Route")
    assert validate_design(data) == []
    path = tmp_path / "flow.mmd"
    export_flowchart(data, path)
    output = path.read_text(encoding="utf-8")
    assert "Arrival" in output
    assert "archive secured" in output
    assert "Alternate Route" in output

def test_rejects_unknown_flow_mission():
    data = sample()
    data["flow"] = [{"from": "Arrival", "condition": "complete", "to": "Unknown Level"}]
    assert any("unknown mission" in issue.lower() for issue in validate_design(data))

def test_rejects_malformed_flow_line():
    with pytest.raises(ValueError):
        build_design("Title", "", "", "", "Arrival\\nExit", "", "", "Arrival -> Exit")
