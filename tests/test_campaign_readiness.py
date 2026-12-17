from modules.campaign_manager import new_campaign, add_mission, add_link
from modules.mission_map import new_map, add_zone, add_objective, save_map
from modules.campaign_readiness import build_campaign_readiness_report, export_campaign_readiness_csv


def test_readiness_report_aggregates_objectives_and_branches(tmp_path):
    mission_map = new_map("Mission A")
    start = add_zone(mission_map, "Start", "Start")
    target = add_zone(mission_map, "Target", "Objective")
    add_objective(mission_map, "Find the target", status="Done", zone_id=target)
    add_objective(mission_map, "Reach extraction", status="Planned", zone_id=start)
    path = tmp_path / "mission.json"
    save_map(mission_map, path)

    campaign = new_campaign("Test")
    first = add_mission(campaign, "Mission A", str(path), status="Ready")
    second = add_mission(campaign, "Mission B")
    add_link(campaign, first, second, "Continue")

    report = build_campaign_readiness_report(campaign)
    assert report["mission_count"] == 2
    assert report["branch_count"] == 1
    assert report["total_objectives"] == 2
    assert report["completed_objectives"] == 1
    assert report["objective_percent"] == 50
    assert report["rows"][0]["readiness"] == "In progress"
    assert report["rows"][1]["readiness"] == "No map linked"


def test_readiness_report_flags_missing_and_ready_maps(tmp_path):
    mission_map = new_map("Ready map")
    add_zone(mission_map, "Start", "Start")
    path = tmp_path / "ready.json"
    save_map(mission_map, path)
    campaign = new_campaign()
    add_mission(campaign, "Ready mission", str(path))
    add_mission(campaign, "Missing mission", str(tmp_path / "missing.json"))

    report = build_campaign_readiness_report(campaign)
    assert report["rows"][0]["readiness"] == "Map ready"
    assert report["rows"][1]["readiness"] == "Blocked"
    assert report["blocked_count"] == 1
    assert report["map_ready_count"] == 1


def test_readiness_csv_export(tmp_path):
    campaign = new_campaign()
    add_mission(campaign, "Unlinked")
    report = build_campaign_readiness_report(campaign)
    output = tmp_path / "readiness.csv"
    export_campaign_readiness_csv(report, output)
    content = output.read_text(encoding="utf-8-sig")
    assert "readiness" in content
    assert "No map linked" in content
