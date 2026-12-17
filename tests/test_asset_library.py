from modules.asset_library import (
    create_library, import_catalog, set_tags, set_notes, create_collection,
    add_to_collection, search_assets, save_library, load_library, validate_library
)


def setup_library(tmp_path):
    root = tmp_path / "assets"
    root.mkdir()
    (root / "tank.obj").write_text("model", encoding="utf-8")
    (root / "sand.png").write_text("image", encoding="utf-8")
    library = create_library(root)
    catalog = {
        "assets": [
            {"path": str(root / "tank.obj"), "category": "model"},
            {"path": str(root / "sand.png"), "category": "image"},
        ]
    }
    assert import_catalog(library, catalog) == 2
    return library


def test_tags_notes_search_and_collection(tmp_path):
    library = setup_library(tmp_path)
    set_tags(library, "tank.obj", ["vehicle", "military", "vehicle"])
    set_notes(library, "tank.obj", "Test model")
    create_collection(library, "Vehicles")
    add_to_collection(library, "Vehicles", "tank.obj")
    assert len(search_assets(library, tag="vehicle")) == 1
    assert len(search_assets(library, category="image")) == 1
    assert library["collections"][0]["assets"] == ["tank.obj"]
    assert validate_library(library) == []


def test_library_round_trip(tmp_path):
    library = setup_library(tmp_path)
    path = tmp_path / "library.json"
    save_library(library, path)
    assert len(load_library(path)["assets"]) == 2


def test_rejects_traversal_and_invalid_collection_reference():
    data = {
        "format": "igi-community-asset-library", "version": 1, "root": "C:/assets",
        "assets": [{"path": "../secret", "category": "model", "tags": []}],
        "collections": [{"name": "Bad", "assets": ["missing.obj"]}],
    }
    assert validate_library(data)
