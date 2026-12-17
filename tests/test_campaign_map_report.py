from modules.campaign_manager import new_campaign, add_mission
from modules.campaign_map_report import build_campaign_map_report, export_campaign_map_report
from modules.mission_map import new_map, add_zone, add_objective, add_connection, save_map


def test_campaign_map_report_counts_linked_map(tmp_path):
    mission_map = new_map("Test Map")
    start = add_zone(mission_map, "Start", "Start")
    target = add_zone(mission_map, "Target", "Objective")
    add_connection(mission_map, start, target, "planned route")
    add_objective(mission_map, "Reach target", zone_id=target)
    map_path = tmp_path / "mission.json"
    save_map(mission_map, map_path)

    campaign = new_campaign("Test Campaign")
    add_mission(campaign, "Mission One", str(map_path))
    rows = build_campaign_map_report(campaign)

    assert len(rows) == 1
    assert rows[0]["map_status"] == "Ready"
    assert rows[0]["map_title"] == "Test Map"
    assert rows[0]["zones"] == 2
    assert rows[0]["objectives"] == 1
    assert rows[0]["connections"] == 1


def test_campaign_map_report_flags_missing_and_unlinked(tmp_path):
    campaign = new_campaign()
    add_mission(campaign, "Missing Map", str(tmp_path / "absent.json"))
    add_mission(campaign, "No Map")
    rows = build_campaign_map_report(campaign)

    assert [row["map_status"] for row in rows] == ["Missing", "Not linked"]


def test_campaign_map_report_flags_invalid_json(tmp_path):
    bad_path = tmp_path / "broken.json"
    bad_path.write_text("{not valid json", encoding="utf-8")
    campaign = new_campaign()
    add_mission(campaign, "Broken Map", str(bad_path))

    row = build_campaign_map_report(campaign)[0]
    assert row["map_status"] == "Invalid"
    assert row["details"]


def test_campaign_map_report_csv_export(tmp_path):
    campaign = new_campaign()
    add_mission(campaign, "Unlinked")
    rows = build_campaign_map_report(campaign)
    output = tmp_path / "audit.csv"

    export_campaign_map_report(rows, output)

    content = output.read_text(encoding="utf-8-sig")
    assert "mission_id,mission,campaign_status,map_status" in content
    assert "Not linked" in content
