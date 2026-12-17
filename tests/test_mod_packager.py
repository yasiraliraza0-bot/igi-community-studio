import json
import zipfile
from pathlib import Path
import pytest
from modules.mod_packager import build_manifest, validate_manifest, save_manifest, load_manifest, export_package

def project(tmp_path):
    root = tmp_path / "demo"
    root.mkdir()
    (root / "readme.txt").write_text("community mod", encoding="utf-8")
    (root / "assets").mkdir()
    (root / "assets" / "map.dat").write_bytes(b"sample asset")
    return root

def test_manifest_and_roundtrip(tmp_path):
    root = project(tmp_path)
    data = build_manifest(root, title="Demo", dependencies=[{"name":"Base Pack","minimum_version":"1.2"}])
    assert validate_manifest(data, root)["valid"]
    target = tmp_path / "manifest.json"
    save_manifest(data, target)
    assert load_manifest(target) == data

def test_detects_modified_file(tmp_path):
    root = project(tmp_path)
    data = build_manifest(root)
    (root / "readme.txt").write_text("changed", encoding="utf-8")
    report = validate_manifest(data, root)
    assert not report["valid"]
    assert any("changed" in issue for issue in report["issues"])

def test_rejects_traversal(tmp_path):
    root = project(tmp_path)
    data = build_manifest(root)
    data["files"][0]["path"] = "../outside"
    assert not validate_manifest(data)["valid"]

def test_export_contains_manifest_and_project_files(tmp_path):
    root = project(tmp_path)
    data = build_manifest(root)
    output = tmp_path / "release.zip"
    result = export_package(root, output, data)
    assert result["files"] == 2
    with zipfile.ZipFile(output) as archive:
        names = archive.namelist()
    assert "demo/package_manifest.json" in names
    assert "demo/readme.txt" in names
