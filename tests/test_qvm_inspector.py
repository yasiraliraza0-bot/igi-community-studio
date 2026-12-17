import hashlib
from pathlib import Path
from modules.qvm_inspector import (
    compare_files, extract_strings, identify_signature, inspect_file, make_hex_dump
)
from modules.analysis_history import AnalysisHistory


def test_inspect_file_returns_metadata_and_strings(tmp_path: Path):
    sample = tmp_path / "sample.qvm"
    payload = b"LOOP\x00\x01Example"
    sample.write_bytes(payload)
    result = inspect_file(sample)
    assert result["name"] == "sample.qvm"
    assert result["size"] == len(payload)
    assert result["sha256"] == hashlib.sha256(payload).hexdigest()
    assert result["header_hex"].startswith("4C 4F 4F 50")
    assert result["strings"][0] == {"offset": 0, "text": "LOOP"}


def test_preview_respects_byte_limit(tmp_path: Path):
    sample = tmp_path / "large.bin"
    sample.write_bytes(bytes(range(32)))
    result = inspect_file(sample, preview_bytes=4)
    assert result["header_hex"] == "00 01 02 03"
    assert result["header_text"] == "...."


def test_extract_strings_reports_offsets_and_skips_short_runs():
    assert extract_strings(b"ab\x00HELLO\x00world!", min_length=4) == [
        {"offset": 3, "text": "HELLO"}, {"offset": 9, "text": "world!"}
    ]


def test_identify_common_signature_and_unknown():
    assert identify_signature(b"MZ\x00\x00") == "Windows executable (PE/DOS header)"
    assert identify_signature(b"random") == "Unknown signature — no built-in match"


def test_hex_dump_has_offsets_and_ascii():
    dump = make_hex_dump(b"AB\x00C")
    assert "00000000" in dump
    assert "41 42 00 43" in dump
    assert "|AB.C|" in dump


def test_compare_files(tmp_path: Path):
    first, second = tmp_path / "one.bin", tmp_path / "two.bin"
    first.write_bytes(b"abcd")
    second.write_bytes(b"abXd!")
    result = compare_files(first, second)
    assert result["identical"] is False
    assert result["first_differing_offsets"] == [2]
    assert result["first_size"] == 4
    assert result["second_size"] == 5


def test_analysis_history_add_search_reopen_and_clear(tmp_path: Path):
    history = AnalysisHistory(tmp_path / "history.sqlite3")
    report = {
        "name": "sample.qvm", "path": str(tmp_path / "sample.qvm"),
        "size": 12, "sha256": "abc123", "signature": "Unknown",
        "strings": [{"offset": 0, "text": "LOOP"}], "hex_dump": "00000000"
    }
    record_id = history.add(report)
    assert len(history.list("sample")) == 1
    assert history.get_report(record_id)["name"] == "sample.qvm"
    history.clear()
    assert history.list() == []



def test_integrity_manifest_detects_change_and_missing(tmp_path: Path):
    from modules.checksum_manifest import create_manifest, verify_manifest

    root = tmp_path / "game"
    root.mkdir()
    stable = root / "stable.dat"
    changed = root / "changed.dat"
    missing = root / "missing.dat"
    stable.write_bytes(b"same")
    changed.write_bytes(b"before")
    missing.write_bytes(b"will disappear")
    manifest = tmp_path / "manifest.json"
    created = create_manifest(root, manifest)
    assert created["file_count"] == 3

    changed.write_bytes(b"after")
    missing.unlink()
    result = verify_manifest(manifest)
    assert result["matched"] == 1
    assert result["changed"] == 1
    assert result["missing"] == 1


def test_integrity_manifest_rejects_unsupported_format(tmp_path: Path):
    import json
    import pytest
    from modules.checksum_manifest import verify_manifest

    manifest = tmp_path / "bad.json"
    manifest.write_text(json.dumps({"format": "other", "version": 1, "entries": []}))
    with pytest.raises(ValueError):
        verify_manifest(manifest)


def test_asset_catalog_classifies_media_types():
    from modules.asset_catalog import classify_asset
    assert classify_asset("wall.dds") == "texture"
    assert classify_asset("menu.png") == "image"
    assert classify_asset("theme.ogg") == "audio"
    assert classify_asset("vehicle.glb") == "model"
    assert classify_asset("unknown.qvm") is None


def test_asset_catalog_scans_without_modifying_files(tmp_path: Path):
    from modules.asset_catalog import scan_assets
    (tmp_path / "textures").mkdir()
    image = tmp_path / "textures" / "wall.png"
    audio = tmp_path / "music.ogg"
    ignored = tmp_path / "script.qvm"
    image.write_bytes(b"fake image data")
    audio.write_bytes(b"fake audio data")
    ignored.write_bytes(b"binary data")
    result = scan_assets(tmp_path)
    assert result["count"] == 2
    assert {item["category"] for item in result["assets"]} == {"image", "audio"}
    assert image.read_bytes() == b"fake image data"
    assert ignored.exists()
