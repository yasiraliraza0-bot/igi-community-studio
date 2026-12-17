from modules.mission_asset_workspace import (
    new_workspace, assign_asset, remove_asset, validate_workspace,
    save_workspace, load_workspace, export_workspace_markdown
)


def test_create_assign_save_load_and_export(tmp_path):
    root = tmp_path / "assets"
    root.mkdir()
    model = root / "soldier.obj"
    model.write_text("# permitted test fixture", encoding="utf-8")
    design_path = tmp_path / "campaign.json"
    design_path.write_text("{}", encoding="utf-8")
    design = {"title": "Test Campaign", "missions": ["Arrival", "Extraction"]}
    data = new_workspace(design_path, root, design)
    assign_asset(data, 0, model, "model")
    assert data["missions"][0]["assets"][0]["path"] == "soldier.obj"
    assert validate_workspace(data) == []
    target = tmp_path / "workspace.json"
    save_workspace(data, target)
    loaded = load_workspace(target)
    assert loaded["missions"][0]["assets"][0]["category"] == "model"
    brief = tmp_path / "plan.md"
    export_workspace_markdown(loaded, brief)
    assert "## 1. Arrival" in brief.read_text(encoding="utf-8")


def test_rejects_asset_outside_root(tmp_path):
    root = tmp_path / "assets"
    root.mkdir()
    outside = tmp_path / "outside.png"
    outside.write_bytes(b"not an actual image")
    data = new_workspace(tmp_path / "design.json", root, {"title": "Test", "missions": ["One"]})
    import pytest
    with pytest.raises(ValueError):
        assign_asset(data, 0, outside, "image")


def test_rejects_traversal_paths():
    data = {
        "format": "igi-community-mission-assets", "version": 1,
        "asset_root": "C:/assets", "missions": [{"name": "One", "assets": [{"path": "../outside.obj"}]}]
    }
    assert validate_workspace(data)
