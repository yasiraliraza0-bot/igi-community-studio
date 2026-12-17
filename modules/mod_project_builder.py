"""Safe starter-project creation, validation and packaging."""
import json, re, shutil, zipfile
from pathlib import Path
FORMAT_VERSION = 1
FOLDERS = ("docs","assets/models","assets/textures","assets/audio","assets/images","source","previews")
def _slug(name):
    value=re.sub(r"[^A-Za-z0-9_-]+","-",name.strip()).strip("-_").lower()
    if not value: raise ValueError("Project name must contain letters or numbers.")
    return value[:48]
def create_project(parent,name,author="",description="",game_version="Project IGI 2",tags=""):
    base=Path(parent).expanduser().resolve()
    base.mkdir(parents=True,exist_ok=True)
    if not base.is_dir(): raise NotADirectoryError(str(base))
    clean=name.strip()
    if not clean or len(clean)>80: raise ValueError("Project name must be 1–80 characters.")
    slug=_slug(clean); target=base/slug
    if target.exists(): raise FileExistsError(f"Folder already exists: {target}")
    target.mkdir()
    try:
        for folder in FOLDERS: (target/folder).mkdir(parents=True,exist_ok=True)
        data={"format":"igi-community-project","format_version":FORMAT_VERSION,"name":clean,"slug":slug,
              "author":author.strip()[:80],"description":description.strip()[:1000],
              "target_game":game_version.strip()[:80],"tags":[x.strip() for x in tags.split(",") if x.strip()][:20],
              "assets":[],"notes":[]}
        (target/"project.json").write_text(json.dumps(data,indent=2),encoding="utf-8")
        (target/"README.md").write_text(
            "# "+clean+"\n\n"+(description.strip() or "A community mod project.")+
            "\n\nAuthor: "+(author.strip() or "Not specified")+"\nTarget: "+game_version.strip()+
            "\n\nFolders: docs, assets/models, assets/textures, assets/audio, assets/images, source, previews.\n\n"
            "Only add assets you created or have permission to use. Do not redistribute copyrighted game files. "
            "Keep original game files outside this project.\n",encoding="utf-8")
        (target/".gitignore").write_text("__pycache__/\n*.py[cod]\n.venv/\n",encoding="utf-8")
        return {"path":str(target),"metadata":data}
    except Exception:
        shutil.rmtree(target,ignore_errors=True); raise
def validate_project(project):
    root=Path(project).expanduser().resolve()
    if not root.is_dir(): raise NotADirectoryError(str(root))
    issues=[]; data={}
    try:
        data=json.loads((root/"project.json").read_text(encoding="utf-8"))
        if data.get("format")!="igi-community-project": issues.append("Unrecognized project format.")
        if data.get("format_version")!=FORMAT_VERSION: issues.append("Unsupported project version.")
        if not isinstance(data.get("name"),str) or not data["name"].strip(): issues.append("Project name is missing.")
    except FileNotFoundError: issues.append("project.json is missing.")
    except (OSError,json.JSONDecodeError): issues.append("project.json is unreadable or invalid JSON.")
    missing=[f for f in FOLDERS if not (root/f).is_dir()]
    if missing: issues.append("Missing folders: "+", ".join(missing))
    if not (root/"README.md").is_file(): issues.append("README.md is missing.")
    return {"valid":not issues,"issues":issues,"name":data.get("name",root.name),
            "path":str(root),"folders_ok":len(FOLDERS)-len(missing),"folder_total":len(FOLDERS)}
def export_project(project,destination):
    root=Path(project).expanduser().resolve(); report=validate_project(root)
    if not report["valid"]: raise ValueError("Project validation failed: "+"; ".join(report["issues"]))
    output=Path(destination).expanduser().resolve()
    if output==root or root in output.parents: raise ValueError("Save the ZIP outside the project folder.")
    output.parent.mkdir(parents=True,exist_ok=True); count=0
    with zipfile.ZipFile(output,"w",zipfile.ZIP_DEFLATED) as archive:
        for path in root.rglob("*"):
            if path.is_symlink() or not path.is_file(): continue
            resolved=path.resolve()
            if root not in resolved.parents: continue
            archive.write(path,Path(root.name)/path.relative_to(root)); count+=1
    return {"path":str(output),"files":count,"size":output.stat().st_size}
