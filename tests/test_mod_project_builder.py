import json, zipfile
from pathlib import Path
import pytest
from modules.mod_project_builder import create_project,validate_project,export_project
def test_create_and_validate(tmp_path):
    result=create_project(tmp_path,"Desert Operations","Tester","Demo","Project IGI 2","missions, assets")
    root=Path(result["path"]); assert validate_project(root)["valid"]
    data=json.loads((root/"project.json").read_text(encoding="utf-8")); assert data["tags"]==["missions","assets"]
def test_refuses_overwrite(tmp_path):
    create_project(tmp_path,"Sample")
    with pytest.raises(FileExistsError): create_project(tmp_path,"Sample")
def test_detects_missing_readme(tmp_path):
    root=Path(create_project(tmp_path,"Sample")["path"]); (root/"README.md").unlink()
    assert not validate_project(root)["valid"]
def test_zip_only_contains_project(tmp_path):
    root=Path(create_project(tmp_path,"Sample")["path"]); (root/"source"/"notes.txt").write_text("hello")
    out=tmp_path/"sample.zip"; result=export_project(root,out)
    with zipfile.ZipFile(out) as z: names=z.namelist()
    assert result["files"]>=4 and any("notes.txt" in n for n in names)
    assert not any("outside" in n for n in names)
