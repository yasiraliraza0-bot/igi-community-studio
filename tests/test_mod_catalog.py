import json
import pytest

from modules.mod_catalog import (
    new_catalog, build_profile, add_profile, update_profile, remove_profile,
    search_profiles, save_catalog, load_catalog, import_catalog, validate_catalog
)


def sample(name="Community Campaign"):
    return build_profile(name, "1.2", "Test Author", category="Campaign",
                         tags=["story", "campaign"], description="A test profile",
                         status="Testing", favorite=True)


def test_add_search_update_remove():
    data = add_profile(new_catalog(), sample())
    assert len(search_profiles(data, "story", category="Campaign")) == 1
    changed = update_profile(data, 0, sample("Updated Campaign"))
    assert changed["mods"][0]["name"] == "Updated Campaign"
    assert remove_profile(changed, 0)["mods"] == []


def test_duplicate_rejected():
    data = add_profile(new_catalog(), sample())
    with pytest.raises(ValueError):
        add_profile(data, sample())


def test_json_round_trip(tmp_path):
    data = add_profile(new_catalog(), sample())
    path = tmp_path / "catalog.json"
    save_catalog(data, path)
    assert load_catalog(path) == data


def test_import_skips_duplicate():
    one = add_profile(new_catalog(), sample())
    merged, added, skipped = import_catalog(one, one)
    assert (added, skipped, len(merged["mods"])) == (0, 1, 1)


def test_rejects_bad_homepage_and_status():
    with pytest.raises(ValueError):
        build_profile("Bad URL", homepage="javascript:alert(1)")
    with pytest.raises(ValueError):
        build_profile("Bad Status", status="Installed-ish")


def test_rejects_invalid_catalog():
    with pytest.raises(ValueError):
        validate_catalog({"format": "wrong", "version": 1, "mods": []})
