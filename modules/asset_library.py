"""Reusable local asset library with tags and named collections."""
import csv
import json
from pathlib import Path

FORMAT = "igi-community-asset-library"
VERSION = 1
MAX_ITEMS = 10000
MAX_COLLECTIONS = 200


def create_library(root):
    base = Path(root).expanduser().resolve()
    if not base.is_dir():
        raise NotADirectoryError(str(base))
    return {"format": FORMAT, "version": VERSION, "root": str(base), "assets": [], "collections": []}


def import_catalog(library, catalog):
    _require_valid(library)
    root = Path(library["root"]).resolve()
    added = 0
    known = {item["path"] for item in library["assets"]}
    for entry in catalog.get("assets", []):
        path = Path(entry.get("path", "")).resolve()
        try:
            relative = path.relative_to(root).as_posix()
        except (ValueError, OSError):
            continue
        if not path.is_file() or relative in known:
            continue
        library["assets"].append({
            "path": relative,
            "category": str(entry.get("category", "unknown"))[:40],
            "tags": [],
            "notes": "",
        })
        known.add(relative)
        added += 1
        if len(library["assets"]) >= MAX_ITEMS:
            break
    return added


def set_tags(library, relative_path, tags):
    _require_valid(library)
    item = _find_asset(library, relative_path)
    cleaned = []
    for tag in tags:
        value = str(tag).strip().lower()[:32]
        if value and value not in cleaned:
            cleaned.append(value)
    item["tags"] = cleaned[:30]
    return item


def set_notes(library, relative_path, notes):
    _require_valid(library)
    item = _find_asset(library, relative_path)
    item["notes"] = str(notes)[:1000]
    return item


def create_collection(library, name):
    _require_valid(library)
    title = str(name).strip()[:80]
    if not title:
        raise ValueError("Collection name is required.")
    if any(c["name"].casefold() == title.casefold() for c in library["collections"]):
        raise ValueError("A collection with that name already exists.")
    if len(library["collections"]) >= MAX_COLLECTIONS:
        raise ValueError(f"Limit: {MAX_COLLECTIONS} collections.")
    collection = {"name": title, "assets": []}
    library["collections"].append(collection)
    return collection


def add_to_collection(library, collection_name, relative_path):
    _require_valid(library)
    _find_asset(library, relative_path)
    collection = next((c for c in library["collections"] if c["name"] == collection_name), None)
    if collection is None:
        raise KeyError("Collection not found.")
    if relative_path not in collection["assets"]:
        collection["assets"].append(relative_path)
    return collection


def search_assets(library, query="", category="all", tag=""):
    _require_valid(library)
    q = str(query).casefold().strip()
    t = str(tag).casefold().strip()
    results = []
    for item in library["assets"]:
        haystack = (item["path"] + " " + item["category"] + " " + item.get("notes", "")).casefold()
        if q and q not in haystack:
            continue
        if category != "all" and item["category"] != category:
            continue
        if t and t not in item.get("tags", []):
            continue
        results.append(item)
    return results


def validate_library(data):
    if not isinstance(data, dict) or data.get("format") != FORMAT:
        return ["Not an IGI Community Studio asset library."]
    issues = []
    if data.get("version") != VERSION:
        issues.append("Unsupported asset library version.")
    if not isinstance(data.get("root"), str) or not data["root"].strip():
        issues.append("Asset root is missing.")
    assets = data.get("assets")
    if not isinstance(assets, list) or len(assets) > MAX_ITEMS:
        issues.append(f"Assets must be a list of at most {MAX_ITEMS} entries.")
        assets = []
    seen = set()
    for item in assets:
        if not isinstance(item, dict) or not isinstance(item.get("path"), str):
            issues.append("Asset entries must contain a relative path.")
            continue
        p = Path(item["path"])
        if p.is_absolute() or ".." in p.parts:
            issues.append("Asset paths must stay inside the library root.")
        if item["path"] in seen:
            issues.append("Duplicate asset paths are not allowed.")
        seen.add(item["path"])
        if not isinstance(item.get("tags", []), list) or any(not isinstance(x, str) for x in item.get("tags", [])):
            issues.append("Asset tags must be a list of text values.")
    collections = data.get("collections")
    if not isinstance(collections, list) or len(collections) > MAX_COLLECTIONS:
        issues.append(f"Collections must be a list of at most {MAX_COLLECTIONS} entries.")
        collections = []
    for collection in collections:
        if not isinstance(collection, dict) or not isinstance(collection.get("name"), str) or not isinstance(collection.get("assets"), list):
            issues.append("Each collection needs a name and asset list.")
            continue
        if any(path not in seen for path in collection["assets"]):
            issues.append("Collections may reference only assets in this library.")
    return issues


def save_library(library, destination):
    _require_valid(library)
    path = Path(destination).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(library, indent=2, ensure_ascii=False), encoding="utf-8")
    return str(path)


def load_library(source):
    data = json.loads(Path(source).expanduser().read_text(encoding="utf-8"))
    _require_valid(data)
    return data


def export_library_csv(library, destination):
    _require_valid(library)
    path = Path(destination).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=["path", "category", "tags", "notes"])
        writer.writeheader()
        for item in library["assets"]:
            writer.writerow({**item, "tags": "; ".join(item.get("tags", []))})
    return str(path)


def _find_asset(library, relative_path):
    for item in library["assets"]:
        if item["path"] == relative_path:
            return item
    raise KeyError("Asset not found in this library.")


def _require_valid(library):
    issues = validate_library(library)
    if issues:
        raise ValueError("; ".join(issues))
