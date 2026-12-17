from pathlib import Path

from modules.mission_library import DEFAULT_GAME_ROOT, discover_missions


def test_discovers_mission_files_from_game_root(tmp_path):
    mission = tmp_path / "missions" / "singleplayer" / "level01"
    mission.mkdir(parents=True)
    (mission / "objects.qvm").write_bytes(b"compiled")
    (mission / "mission.qsc").write_text("// metadata", encoding="utf-8")

    rows = discover_missions(tmp_path)

    assert len(rows) == 1
    assert rows[0]["name"] == "level01"
    assert rows[0]["group"] == "singleplayer"
    assert rows[0]["has_compiled"] is True
    assert rows[0]["has_source"] is False


def test_accepts_missions_folder_directly(tmp_path):
    (tmp_path / "objects.qsc").write_text("// readable source", encoding="utf-8")

    rows = discover_missions(tmp_path)

    assert len(rows) == 1
    assert rows[0]["name"] == tmp_path.name
    assert rows[0]["has_source"] is True


def test_reports_missing_missions_directory(tmp_path):
    try:
        discover_missions(tmp_path)
    except FileNotFoundError:
        pass
    else:
        raise AssertionError("Expected missing missions folder to be reported")


def test_default_game_root_matches_configured_installation():
    assert str(DEFAULT_GAME_ROOT) == r"C:\MagiPacks\Project IGI 2 - Covert Strike"
