"""Generic, safe mod package manifests and ZIP export (not an IGI compiler)."""
import hashlib
import json
import re
import zipfile
from pathlib import Path, PurePosixPath

FORMAT = "igi-community-package"
VERSION = 1
MAX_FILES = 10000
MAX_FILE_BYTES = 256 * 1024 * 1024
MAX_DEPENDENCIES = 100

def _safe_relative(value):
    text = str(value).replace("\\\\", "/")
    path = PurePosixPath(text)
    if not text or path.is_absolute() or any(part in ("", ".", "..") for part in path.parts):
        raise ValueError(f"Unsafe relative path: {value}")
    if path.parts and ":" in path.parts[0]:
        raise ValueError(f"Drive-qualified path is not allowed: {value}")
    return path.as_posix()

def _hash(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def build_manifest(project, title=None, version="1.0.0", author="", description="", target="Project IGI 2", dependencies=None):
    root = Path(project).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(str(root))
    if not re.fullmatch(r"[0-9A-Za-z][0-9A-Za-z.+_-]{0,39}", version.strip()):
        raise ValueError("Version must be 1–40 characters using letters, numbers, dot, plus, underscore or hyphen.")
    deps = []
    for item in (dependencies or [])[:MAX_DEPENDENCIES]:
        name = str(item.get("name", "")).strip()
        minimum = str(item.get("minimum_version", "")).strip()
        if not name or len(name) > 80 or len(minimum) > 40:
            raise ValueError("Each dependency needs a name (1–80 chars); minimum version is limited to 40 chars.")
        deps.append({"name": name, "minimum_version": minimum})
    files = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            continue
        if not path.is_file():
            continue
        resolved = path.resolve()
        if root not in resolved.parents:
            continue
        relative = _safe_relative(path.relative_to(root).as_posix())
        if relative in ("package_manifest.json",):
            continue
        size = path.stat().st_size
        if size > MAX_FILE_BYTES:
            raise ValueError(f"File exceeds 256 MiB limit: {relative}")
        files.append({"path": relative, "size": size, "sha256": _hash(path)})
        if len(files) > MAX_FILES:
            raise ValueError(f"Package exceeds {MAX_FILES} files.")
    if not files:
        raise ValueError("No package files found. Add your own mod files first.")
    return {
        "format": FORMAT, "format_version": VERSION,
        "title": (title or root.name).strip()[:100],
        "version": version.strip(), "author": author.strip()[:80],
        "description": description.strip()[:2000], "target": target.strip()[:100],
        "dependencies": deps, "files": files
    }

def validate_manifest(manifest, project=None):
    issues = []
    if not isinstance(manifest, dict) or manifest.get("format") != FORMAT:
        return {"valid": False, "issues": ["Unrecognized package manifest."]}
    if manifest.get("format_version") != VERSION:
        issues.append("Unsupported manifest version.")
    files = manifest.get("files")
    if not isinstance(files, list) or not files or len(files) > MAX_FILES:
        issues.append("File list is missing, empty or exceeds the limit.")
        files = []
    seen = set()
    for entry in files:
        try:
            rel = _safe_relative(entry.get("path", ""))
            if rel in seen:
                issues.append(f"Duplicate path: {rel}")
            seen.add(rel)
            if not isinstance(entry.get("size"), int) or entry["size"] < 0:
                issues.append(f"Invalid size: {rel}")
            if not re.fullmatch(r"[0-9a-f]{64}", str(entry.get("sha256", ""))):
                issues.append(f"Invalid SHA-256: {rel}")
            if project is not None:
                root = Path(project).expanduser().resolve()
                target = (root / rel).resolve()
                if root not in target.parents or not target.is_file():
                    issues.append(f"Missing or unsafe file: {rel}")
                elif target.stat().st_size != entry["size"] or _hash(target) != entry["sha256"]:
                    issues.append(f"File changed since manifest creation: {rel}")
        except (ValueError, AttributeError, OSError) as exc:
            issues.append(str(exc))
    deps = manifest.get("dependencies", [])
    if not isinstance(deps, list) or len(deps) > MAX_DEPENDENCIES:
        issues.append("Dependency list is invalid or too large.")
    else:
        for dep in deps:
            if not isinstance(dep, dict) or not str(dep.get("name", "")).strip():
                issues.append("A dependency entry has no name.")
    return {"valid": not issues, "issues": issues, "file_count": len(files),
            "dependency_count": len(deps) if isinstance(deps, list) else 0}

def save_manifest(manifest, destination):
    report = validate_manifest(manifest)
    if not report["valid"]:
        raise ValueError("Cannot save invalid manifest: " + "; ".join(report["issues"]))
    Path(destination).write_text(json.dumps(manifest, indent=2), encoding="utf-8")

def load_manifest(source):
    data = json.loads(Path(source).read_text(encoding="utf-8"))
    report = validate_manifest(data)
    if not report["valid"]:
        raise ValueError("Invalid package manifest: " + "; ".join(report["issues"]))
    return data

def export_package(project, destination, manifest=None):
    root = Path(project).expanduser().resolve()
    data = manifest or build_manifest(root)
    report = validate_manifest(data, root)
    if not report["valid"]:
        raise ValueError("Package validation failed: " + "; ".join(report["issues"]))
    output = Path(destination).expanduser().resolve()
    if output == root or root in output.parents:
        raise ValueError("Save the ZIP outside the project folder.")
    output.parent.mkdir(parents=True, exist_ok=True)
    manifest_path = root / "package_manifest.json"
    manifest_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    try:
        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.write(manifest_path, Path(root.name) / "package_manifest.json")
            for item in data["files"]:
                rel = _safe_relative(item["path"])
                source = (root / rel).resolve()
                if root not in source.parents or not source.is_file():
                    raise ValueError(f"Unsafe or missing package file: {rel}")
                archive.write(source, Path(root.name) / rel)
    finally:
        try:
            manifest_path.unlink()
        except OSError:
            pass
    return {"path": str(output), "files": len(data["files"]), "size": output.stat().st_size}
