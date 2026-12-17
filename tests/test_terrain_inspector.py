from pathlib import Path

import pytest

from modules.terrain_inspector import inspect_terrain_file, scan_terrain_files


def test_inspect_terrain_file_reports_hash_and_hex(tmp_path):
    path = tmp_path / "terrain.thm"
    path.write_bytes(bytes(range(32)))
    result = inspect_terrain_file(path)
    assert result["extension"] == ".thm"
    assert result["size"] == 32
    assert result["preview_bytes"] == 32
    assert result["header_hex"].startswith("00 01 02")
    assert "00000000" in result["hex_dump"]
    assert len(result["sha256"]) == 64


def test_inspector_rejects_unrecognized_extension(tmp_path):
    path = tmp_path / "objects.qvm"
    path.write_bytes(b"not terrain")
    with pytest.raises(ValueError):
        inspect_terrain_file(path)


def test_scan_finds_only_documented_terrain_extensions(tmp_path):
    (tmp_path / "a.thm").write_bytes(b"a")
    (tmp_path / "b.tmm").write_bytes(b"b")
    (tmp_path / "c.qvm").write_bytes(b"c")
    rows = scan_terrain_files(tmp_path)
    assert {path.suffix for path, _ in rows} == {".thm", ".tmm"}
