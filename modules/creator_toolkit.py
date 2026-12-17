"""Safe workspace, asset, backup and release utilities."""
import csv, hashlib, json, zipfile
from pathlib import Path, PurePosixPath
from datetime import datetime, timezone

MAX_FILES = 10000
MAX_FILE_BYTES = 256 * 1024 * 1024
SNAPSHOT_FORMAT = "igi-community-workspace-snapshot"

def _hash(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""): h.update(chunk)
    return h.hexdigest()

def _relative(value):
    text = str(value).replace("\\", "/")
    parts = text.split("/")
    if not text or text.startswith("/") or any(x in ("", ".", "..") for x in parts) or ":" in parts[0]:
        raise ValueError("Unsafe relative path: " + text)
    return PurePosixPath(*parts).as_posix()

def scan_workspace(root):
    base = Path(root).expanduser().resolve()
    if not base.is_dir(): raise NotADirectoryError(str(base))
    rows, skipped = [], 0
    for p in sorted(base.rglob("*")):
        try:
            if p.is_symlink() or not p.is_file(): continue
            if base not in p.resolve().parents: skipped += 1; continue
            rows.append({"path":p.relative_to(base).as_posix(),"size":p.stat().st_size,
                         "extension":p.suffix.lower() or "(no extension)","sha256":_hash(p)})
            if len(rows) >= MAX_FILES: skipped += 1; break
        except OSError: skipped += 1
    return {"root":str(base),"files":rows,"count":len(rows),"total_bytes":sum(x["size"] for x in rows),"skipped":skipped}

def compare_assets(first, second):
    a,b=Path(first).expanduser().resolve(),Path(second).expanduser().resolve()
    if not a.is_file() or not b.is_file(): raise FileNotFoundError("Choose two existing files.")
    return {"first":str(a),"second":str(b),"same_size":a.stat().st_size==b.stat().st_size,
            "same_hash":_hash(a)==_hash(b),"first_size":a.stat().st_size,"second_size":b.stat().st_size,
            "first_extension":a.suffix.lower(),"second_extension":b.suffix.lower(),
            "first_hash":_hash(a),"second_hash":_hash(b)}

def plan_batch_rename(root, find_text, replace_text, recursive=True):
    base=Path(root).expanduser().resolve()
    if not base.is_dir(): raise NotADirectoryError(str(base))
    if not find_text: raise ValueError("Enter text to find in filenames.")
    rows=[]; destinations=set()
    for p in (base.rglob("*") if recursive else base.iterdir()):
        if p.is_symlink() or not p.is_file() or find_text not in p.name: continue
        name=p.name.replace(find_text,replace_text)
        if not name or Path(name).name!=name: raise ValueError("Unsafe proposed filename.")
        dst=p.with_name(name); key=str(dst).casefold()
        if key in destinations: raise ValueError("Duplicate rename destination.")
        destinations.add(key)
        rows.append({"source":str(p),"destination":str(dst),"changed":p.name!=name})
    sources={str(Path(x["source"]).resolve()).casefold() for x in rows}
    for row in rows:
        dst=Path(row["destination"])
        if dst.exists() and str(dst.resolve()).casefold() not in sources: raise FileExistsError(str(dst))
    return rows

def apply_batch_rename(plan):
    rows=[x for x in plan if x.get("changed")]
    src=[Path(x["source"]).resolve() for x in rows]; dst=[Path(x["destination"]).resolve() for x in rows]
    if len({str(x).casefold() for x in dst})!=len(dst): raise ValueError("Rename destinations are not unique.")
    for a,b in zip(src,dst):
        if not a.is_file() or a.is_symlink(): raise FileNotFoundError("Source changed: "+str(a))
        if b.exists() and b not in src: raise FileExistsError("Destination appeared: "+str(b))
    staged=[]
    completed=[]
    try:
        for i,p in enumerate(src):
            t=p.with_name(p.name+".igi-stage-"+str(i))
            if t.exists(): raise FileExistsError(str(t))
            p.rename(t); staged.append(t)
        for t,p in zip(staged,dst):
            t.rename(p)
            completed.append((p, src[len(completed)]))
    except Exception:
        for current, original in reversed(completed):
            if current.exists() and not original.exists():
                current.rename(original)
        for temp, original in zip(staged[len(completed):], src[len(completed):]):
            if temp.exists() and not original.exists():
                temp.rename(original)
        raise
    return len(rows)

def create_workspace_snapshot(root,destination):
    base=Path(root).expanduser().resolve(); out=Path(destination).expanduser().resolve()
    if not base.is_dir(): raise NotADirectoryError(str(base))
    if out==base or base in out.parents: raise ValueError("Save snapshot outside the workspace.")
    entries=[]
    for p in sorted(base.rglob("*")):
        if p.is_symlink() or not p.is_file() or base not in p.resolve().parents: continue
        rel=_relative(p.relative_to(base).as_posix()); size=p.stat().st_size
        if size>MAX_FILE_BYTES: raise ValueError("File exceeds 256 MiB: "+rel)
        entries.append({"path":rel,"size":size,"sha256":_hash(p)})
        if len(entries)>MAX_FILES: raise ValueError("Workspace exceeds 10,000 files.")
    manifest={"format":SNAPSHOT_FORMAT,"version":1,"source_name":base.name,"files":entries}
    out.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
        z.writestr("snapshot_manifest.json",json.dumps(manifest,indent=2))
        for item in entries: z.write(base/item["path"],item["path"])
    return {"path":str(out),"files":len(entries),"size":out.stat().st_size}

def inspect_workspace_snapshot(snapshot):
    with zipfile.ZipFile(snapshot) as z:
        names=z.namelist()
        if len(names)>MAX_FILES+1 or len(names)!=len(set(names)) or "snapshot_manifest.json" not in names:
            raise ValueError("Snapshot has missing, duplicate or excessive entries.")
        data=json.loads(z.read("snapshot_manifest.json").decode("utf-8"))
        if data.get("format")!=SNAPSHOT_FORMAT or data.get("version")!=1: raise ValueError("Unsupported snapshot.")
        expected=set()
        for item in data.get("files",[]):
            rel=_relative(item.get("path",""))
            if rel in expected or rel not in names: raise ValueError("Missing or duplicate entry: "+rel)
            expected.add(rel); raw=z.read(rel)
            if len(raw)!=item.get("size") or hashlib.sha256(raw).hexdigest()!=item.get("sha256"):
                raise ValueError("Integrity check failed: "+rel)
        if expected!=set(names)-{"snapshot_manifest.json"}: raise ValueError("Snapshot contains unlisted files.")
        return {"source_name":data.get("source_name","workspace"),"files":len(expected),
                "total_bytes":sum(x["size"] for x in data.get("files",[]))}

def restore_workspace_snapshot(snapshot,destination):
    target=Path(destination).expanduser().resolve()
    if target.exists() and (not target.is_dir() or any(target.iterdir())): raise ValueError("Restore destination must be new or empty.")
    inspect_workspace_snapshot(snapshot)
    staging=target.with_name(target.name+".igi-staging")
    if staging.exists(): raise FileExistsError(str(staging))
    target.parent.mkdir(parents=True,exist_ok=True); staging.mkdir()
    try:
        with zipfile.ZipFile(snapshot) as z:
            data=json.loads(z.read("snapshot_manifest.json").decode("utf-8"))
            for item in data["files"]:
                rel=_relative(item["path"]); out=(staging/rel).resolve()
                if staging not in out.parents: raise ValueError("Unsafe restore path.")
                out.parent.mkdir(parents=True,exist_ok=True); out.write_bytes(z.read(rel))
        if target.exists(): target.rmdir()
        staging.rename(target)
    except Exception:
        import shutil; shutil.rmtree(staging,ignore_errors=True); raise
    return str(target)

def build_asset_dependency_report(workspace):
    root=Path(workspace["asset_root"]).expanduser().resolve(); rows=[]; seen={}
    for mission in workspace.get("missions",[]):
        for asset in mission.get("assets",[]):
            rel=_relative(asset.get("path","")); p=(root/rel).resolve()
            if root not in p.parents: raise ValueError("Asset reference escapes its root.")
            exists=p.is_file(); rows.append({"mission":mission.get("name",""),"asset":rel,
                "category":asset.get("category","unknown"),"exists":exists,"size":p.stat().st_size if exists else 0})
            seen.setdefault(rel,[]).append(mission.get("name",""))
    return {"rows":rows,"assignment_count":len(rows),"unique_assets":len(seen),
            "shared_assets":{k:v for k,v in seen.items() if len(v)>1},
            "missing_count":sum(not x["exists"] for x in rows)}

def export_dependency_csv(report,destination):
    p=Path(destination).expanduser(); p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=["mission","asset","category","exists","size"]); w.writeheader(); w.writerows(report["rows"])
    return str(p)

def build_release_checklist(project):
    root=Path(project).expanduser().resolve()
    if not root.is_dir(): raise NotADirectoryError(str(root))
    names={p.name.casefold() for p in root.iterdir() if p.is_file()}
    checks=[
        ("README or project documentation",any(x.startswith("readme") for x in names)),
        ("License information",any(x.startswith("license") for x in names)),
        ("Release notes / changelog",any(x.startswith("changelog") for x in names)),
        ("Package manifest","package_manifest.json" in names),
        ("Test folder",(root/"tests").is_dir()),
        ("No obvious temporary files",not any(x.endswith((".tmp",".bak",".old")) for x in names))]
    return {"project":str(root),"checks":[{"label":x,"passed":ok} for x,ok in checks],
            "passed":sum(ok for _,ok in checks),"total":len(checks)}

def save_project_journal(path,entry,category="Note"):
    p=Path(path).expanduser(); data={"format":"igi-community-project-journal","version":1,"entries":[]}
    if p.exists():
        data=json.loads(p.read_text(encoding="utf-8"))
        if data.get("format")!="igi-community-project-journal" or data.get("version")!=1: raise ValueError("Unrecognized journal.")
    value=str(entry).strip()
    if not value or len(value)>2000: raise ValueError("Journal entry must contain 1–2,000 characters.")
    data["entries"].append({"timestamp":datetime.now(timezone.utc).isoformat(),"category":str(category)[:40],"text":value})
    p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding="utf-8")
    return data

def export_workspace_portfolio(root,destination):
    report=scan_workspace(root); p=Path(destination).expanduser(); p.parent.mkdir(parents=True,exist_ok=True)
    types={}
    for item in report["files"]: types[item["extension"]]=types.get(item["extension"],0)+1
    lines=["# Workspace Portfolio","",f"Root: {report['root']}",f"Files indexed: {report['count']}",
           f"Total size: {report['total_bytes']:,} bytes","","## File types"]
    lines += [f"- {ext}: {count}" for ext,count in sorted(types.items())]
    lines += ["","## Largest files"]
    lines += [f"- {x['path']} — {x['size']:,} bytes" for x in sorted(report["files"],key=lambda x:x["size"],reverse=True)[:20]]
    p.write_text("\n".join(lines)+"\n",encoding="utf-8")
    return {"path":str(p),"report":report,"types":types}
