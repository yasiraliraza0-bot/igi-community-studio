"""Create and verify read-only SHA-256 integrity manifests."""
import hashlib
import json
from pathlib import Path

MANIFEST_FORMAT = "igi-community-studio-integrity"
MANIFEST_VERSION = 1
MAX_FILES = 5000
MAX_FILE_BYTES = 256 * 1024 * 1024


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def create_manifest(root: str | Path, output_path: str | Path) -> dict:
    """Hash files under root and write a JSON manifest outside/inside it as requested."""
    base = Path(root).resolve()
    destination = Path(output_path).resolve()
    if not base.is_dir():
        raise ValueError("Workspace root is not a directory.")
    entries = []
    skipped = 0
    for candidate in base.rglob("*"):
        if not candidate.is_file():
            continue
        try:
            resolved = candidate.resolve()
            if resolved == destination:
                continue
            if not resolved.is_relative_to(base):
                skipped += 1
                continue
            size = candidate.stat().st_size
            if size > MAX_FILE_BYTES:
                skipped += 1
                continue
            entries.append({
                "path": candidate.relative_to(base).as_posix(),
                "size": size,
                "sha256": _hash_file(candidate),
            })
        except OSError:
            skipped += 1
        if len(entries) >= MAX_FILES:
            break
    payload = {
        "format": MANIFEST_FORMAT,
        "version": MANIFEST_VERSION,
        "root": str(base),
        "file_count": len(entries),
        "skipped": skipped,
        "entries": entries,
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return {"file_count": len(entries), "skipped": skipped, "manifest": str(destination)}


def verify_manifest(manifest_path: str | Path) -> dict:
    """Verify recorded files without changing them or following paths outside the root."""
    source = Path(manifest_path)
    payload = json.loads(source.read_text(encoding="utf-8"))
    if payload.get("format") != MANIFEST_FORMAT or payload.get("version") != MANIFEST_VERSION:
        raise ValueError("Unsupported or invalid IGI Community Studio manifest.")
    root = Path(payload.get("root", "")).resolve()
    if not root.is_dir():
        raise ValueError("The original workspace folder cannot be found.")
    entries = payload.get("entries")
    if not isinstance(entries, list) or len(entries) > MAX_FILES:
        raise ValueError("Manifest entries are invalid or exceed the safety limit.")
    results = []
    counts = {"matched": 0, "changed": 0, "missing": 0, "unsafe": 0}
    for entry in entries:
        relative = Path(str(entry.get("path", "")))
        target = (root / relative).resolve()
        try:
            target.relative_to(root)
        except ValueError:
            counts["unsafe"] += 1
            results.append({"status": "UNSAFE PATH", "path": str(relative), "details": "Path escapes workspace root"})
            continue
        if not target.is_file():
            counts["missing"] += 1
            results.append({"status": "MISSING", "path": str(relative), "details": "File not found"})
            continue
        try:
            size = target.stat().st_size
            digest = _hash_file(target)
        except OSError as exc:
            counts["changed"] += 1
            results.append({"status": "ERROR", "path": str(relative), "details": str(exc)})
            continue
        if size == int(entry.get("size", -1)) and digest == entry.get("sha256"):
            counts["matched"] += 1
            results.append({"status": "MATCH", "path": str(relative), "details": "Size and SHA-256 match"})
        else:
            counts["changed"] += 1
            results.append({"status": "CHANGED", "path": str(relative), "details": "Size or SHA-256 differs"})
    return {**counts, "results": results, "root": str(root)}
