import pytest
from modules.campaign_manager import (new_campaign, add_mission, add_link, validate_campaign,
    save_campaign, load_campaign, export_campaign_brief)

def sample():
    data = new_campaign("Test Campaign", "Community")
    a = add_mission(data, "Arrival")
    b = add_mission(data, "Relay")
    add_link(data, a, b, "Primary route")
    return data

def test_add_and_validate_campaign():
    data = sample()
    assert len(data["missions"]) == 2
    assert len(data["links"]) == 1
    assert validate_campaign(data) == []

def test_duplicate_mission_and_bad_link_rejected():
    data = sample()
    with pytest.raises(ValueError): add_mission(data, "arrival")
    with pytest.raises(ValueError): add_link(data, "missing", data["missions"][0]["id"])

def test_round_trip_and_brief_export(tmp_path):
    data = sample()
    path = tmp_path / "campaign.json"
    save_campaign(data, path)
    assert load_campaign(path)["title"] == "Test Campaign"
    brief = tmp_path / "campaign.md"
    export_campaign_brief(data, brief)
    assert "Arrival" in brief.read_text(encoding="utf-8")
    assert "Primary route" in brief.read_text(encoding="utf-8")

def test_validation_rejects_bad_reference():
    data = sample()
    data["links"][0]["to"] = "missing"
    assert any("missing" in issue.lower() for issue in validate_campaign(data))
