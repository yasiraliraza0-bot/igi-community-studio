"""Local mod catalog for IGI Community Studio. Stores metadata only; never installs or edits game files."""
import csv
import json
from pathlib import Path
from urllib.parse import urlparse

FORMAT = "igi-community-mod-catalog"
VERSION = 1
MAX_MODS = 5000
MAX_TEXT = 4000
STATUSES = {"Planned", "Testing", "Installed", "Archived"}
CATEGORIES = {"Campaign", "Mission", "Gameplay", "Visual", "Audio", "Tool", "Other"}


def _clean(value, limit=MAX_TEXT):
    return str(value or "").strip()[:limit]


def build_profile(name, version="1.0", author="", target="Project IGI 2",
                  category="Other", description="", tags=None, homepage="",
                  project_path="", status="Planned", favorite=False):
    name = _clean(name, 120)
    if not name:
        raise ValueError("Mod name is required.")
    if category not in CATEGORIES:
        raise ValueError("Unknown mod category.")
    if status not in STATUSES:
        raise ValueError("Unknown mod status.")
    homepage = _clean(homepage, 500)
    if homepage and urlparse(homepage).scheme not in {"http", "https"}:
        raise ValueError("Homepage must be an http or https URL.")
    clean_tags = []
    for tag in (tags or []):
        tag = _clean(tag, 32)
        if tag and tag.casefold() not in {x.casefold() for x in clean_tags}:
            clean_tags.append(tag)
        if len(clean_tags) >= 30:
            break
    return {
        "name": name, "version": _clean(version, 40), "author": _clean(author, 120),
        "target": _clean(target, 120), "category": category,
        "description": _clean(description), "tags": clean_tags,
        "homepage": homepage, "project_path": _clean(project_path, 1000),
        "status": status, "favorite": bool(favorite)
    }


def new_catalog():
    return {"format": FORMAT, "version": VERSION, "mods": []}


def validate_catalog(data):
    if not isinstance(data, dict) or data.get("format") != FORMAT:
        raise ValueError("This is not an IGI Community Studio mod catalog.")
    if data.get("version") != VERSION or not isinstance(data.get("mods"), list):
        raise ValueError("Unsupported catalog version or invalid mod list.")
    if len(data["mods"]) > MAX_MODS:
        raise ValueError("Catalog exceeds the 5,000 profile limit.")
    seen = set()
    clean = new_catalog()
    for raw in data["mods"]:
        if not isinstance(raw, dict):
            raise ValueError("Invalid mod profile.")
        profile = build_profile(**{k: raw.get(k) for k in (
            "name", "version", "author", "target", "category", "description",
            "tags", "homepage", "project_path", "status", "favorite"
        )})
        key = (profile["name"].casefold(), profile["author"].casefold(), profile["version"].casefold())
        if key in seen:
            raise ValueError("Duplicate mod profile: " + profile["name"])
        seen.add(key)
        clean["mods"].append(profile)
    return clean


def add_profile(catalog, profile):
    data = validate_catalog(catalog)
    item = build_profile(**profile)
    key = (item["name"].casefold(), item["author"].casefold(), item["version"].casefold())
    for existing in data["mods"]:
        other = (existing["name"].casefold(), existing["author"].casefold(), existing["version"].casefold())
        if key == other:
            raise ValueError("That mod profile already exists.")
    if len(data["mods"]) >= MAX_MODS:
        raise ValueError("Catalog is full.")
    data["mods"].append(item)
    return data


def update_profile(catalog, index, profile):
    data = validate_catalog(catalog)
    if not 0 <= index < len(data["mods"]):
        raise IndexError("Mod profile no longer exists.")
    old = data["mods"].pop(index)
    try:
        return add_profile(data, profile)
    except Exception:
        data["mods"].insert(index, old)
        raise


def remove_profile(catalog, index):
    data = validate_catalog(catalog)
    if not 0 <= index < len(data["mods"]):
        raise IndexError("Mod profile no longer exists.")
    del data["mods"][index]
    return data


def search_profiles(catalog, query="", category="All", status="All", favorites_only=False):
    data = validate_catalog(catalog)
    terms = _clean(query, 200).casefold()
    found = []
    for index, item in enumerate(data["mods"]):
        haystack = " ".join([item["name"], item["version"], item["author"], item["target"],
                             item["category"], item["description"], " ".join(item["tags"])]).casefold()
        if terms and terms not in haystack:
            continue
        if category != "All" and item["category"] != category:
            continue
        if status != "All" and item["status"] != status:
            continue
        if favorites_only and not item["favorite"]:
            continue
        found.append({"index": index, **item})
    return found


def save_catalog(catalog, destination):
    data = validate_catalog(catalog)
    Path(destination).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def load_catalog(source):
    return validate_catalog(json.loads(Path(source).read_text(encoding="utf-8")))


def import_catalog(current, incoming):
    result = validate_catalog(current)
    other = validate_catalog(incoming)
    added = 0
    skipped = 0
    for item in other["mods"]:
        try:
            result = add_profile(result, item)
            added += 1
        except ValueError:
            skipped += 1
    return result, added, skipped


def export_catalog_csv(catalog, destination):
    data = validate_catalog(catalog)
    fields = ["name", "version", "author", "target", "category", "status",
              "favorite", "tags", "description", "homepage", "project_path"]
    with open(destination, "w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for item in data["mods"]:
            row = dict(item)
            row["tags"] = ", ".join(row["tags"])
            writer.writerow(row)
