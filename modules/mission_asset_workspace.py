"""Mission-to-asset reference workspace; stores paths only and never edits assets."""
import json
from pathlib import Path

FORMAT = "igi-community-mission-assets"
VERSION = 1
MAX_ASSIGNMENTS = 1000


def new_workspace(design_path, asset_root, design):
    design_file = Path(design_path).expanduser().resolve()
    root = Path(asset_root).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(str(root))
    missions = design.get("missions", [])
    if not isinstance(missions, list) or not missions:
        raise ValueError("The design must contain at least one mission.")
    return {
        "format": FORMAT,
        "version": VERSION,
        "design_file": str(design_file),
        "design_title": str(design.get("title", "Untitled campaign")),
        "asset_root": str(root),
        "missions": [
            {"name": str(name), "assets": []}
            for name in missions
        ],
    }


def assign_asset(data, mission_index, asset_path, category="unknown"):
    issues = validate_workspace(data)
    if issues:
        raise ValueError("; ".join(issues))
    if not 0 <= mission_index < len(data["missions"]):
        raise IndexError("Mission selection is out of range.")
    root = Path(data["asset_root"]).resolve()
    path = Path(asset_path).resolve()
    try:
        relative = path.relative_to(root)
    except ValueError:
        raise ValueError("Only assets inside the selected asset root can be assigned.")
    if not path.is_file():
        raise FileNotFoundError(str(path))
    item = {"path": relative.as_posix(), "category": str(category)[:40]}
    assets = data["missions"][mission_index]["assets"]
    if item not in assets:
        if sum(len(m["assets"]) for m in data["missions"]) >= MAX_ASSIGNMENTS:
            raise ValueError(f"Limit: {MAX_ASSIGNMENTS} asset assignments.")
        assets.append(item)
    return data


def remove_asset(data, mission_index, asset_index):
    if not 0 <= mission_index < len(data.get("missions", [])):
        raise IndexError("Mission selection is out of range.")
    assets = data["missions"][mission_index]["assets"]
    if not 0 <= asset_index < len(assets):
        raise IndexError("Asset selection is out of range.")
    del assets[asset_index]
    return data


def validate_workspace(data):
    if not isinstance(data, dict) or data.get("format") != FORMAT:
        return ["Not an IGI Community Studio mission-asset workspace."]
    issues = []
    if data.get("version") != VERSION:
        issues.append("Unsupported workspace version.")
    if not isinstance(data.get("asset_root"), str) or not data["asset_root"].strip():
        issues.append("Asset root is missing.")
    missions = data.get("missions")
    if not isinstance(missions, list) or not missions or len(missions) > 50:
        issues.append("Workspace must contain between 1 and 50 missions.")
        return issues
    count = 0
    for mission in missions:
        if not isinstance(mission, dict) or not isinstance(mission.get("name"), str):
            issues.append("Each mission must have a text name.")
            continue
        assets = mission.get("assets")
        if not isinstance(assets, list):
            issues.append("Each mission must have an asset list.")
            continue
        for asset in assets:
            count += 1
            if not isinstance(asset, dict) or not isinstance(asset.get("path"), str):
                issues.append("Asset entries must contain a relative path.")
                break
            candidate = Path(asset["path"])
            if candidate.is_absolute() or ".." in candidate.parts:
                issues.append("Asset paths must stay relative to the asset root.")
                break
    if count > MAX_ASSIGNMENTS:
        issues.append(f"Workspace exceeds {MAX_ASSIGNMENTS} asset assignments.")
    return issues


def save_workspace(data, destination):
    issues = validate_workspace(data)
    if issues:
        raise ValueError("; ".join(issues))
    path = Path(destination).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return str(path)


def load_workspace(source):
    data = json.loads(Path(source).expanduser().read_text(encoding="utf-8"))
    issues = validate_workspace(data)
    if issues:
        raise ValueError("; ".join(issues))
    return data


def export_workspace_markdown(data, destination):
    issues = validate_workspace(data)
    if issues:
        raise ValueError("; ".join(issues))
    lines = [
        "# Mission Asset Plan",
        "",
        f"**Campaign:** {data.get('design_title', 'Untitled campaign')}",
        f"**Asset root:** {data['asset_root']}",
        "",
    ]
    for index, mission in enumerate(data["missions"], 1):
        lines.extend([f"## {index}. {mission['name']}", ""])
        if not mission["assets"]:
            lines.append("_No assets assigned._")
        for asset in mission["assets"]:
            lines.append(f"- [{asset.get('category', 'unknown')}] {asset['path']}")
        lines.append("")
    lines.extend([
        "---",
        "Generated by IGI Community Studio. This is a reference plan; it does not package, convert or modify game assets.",
    ])
    path = Path(destination).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)
