"""Campaign-level planning data. References mission map JSON files; does not compile game campaigns."""
import json
import math
from pathlib import Path

FORMAT = "igi-community-campaign"
VERSION = 1
MAX_MISSIONS = 200
MAX_LINKS = 500

def new_campaign(title="Untitled Campaign", author=""):
    return {"format": FORMAT, "version": VERSION, "title": str(title).strip()[:120] or "Untitled Campaign",
            "author": str(author).strip()[:80], "description": "", "missions": [], "links": [], "layout": {}}

def add_mission(data, name, mission_file="", order=None, status="Planned", notes=""):
    if not isinstance(data, dict) or data.get("format") != FORMAT:
        raise ValueError("Invalid campaign document.")
    missions = data.setdefault("missions", [])
    if len(missions) >= MAX_MISSIONS:
        raise ValueError(f"Limit: {MAX_MISSIONS} missions per campaign.")
    name = str(name).strip()
    if not name or len(name) > 120:
        raise ValueError("Mission name must contain 1–120 characters.")
    if any(m["name"].casefold() == name.casefold() for m in missions):
        raise ValueError("Mission names must be unique.")
    if status not in ("Planned", "In Design", "Ready", "Complete"):
        raise ValueError("Unknown mission status.")
    mid = "M" + str(max([int(m["id"][1:]) for m in missions if isinstance(m.get("id"), str) and m["id"].startswith("M") and m["id"][1:].isdigit()] or [0]) + 1)
    if order is None:
        order = max([m.get("order", 0) for m in missions] or [0]) + 1
    if not isinstance(order, int) or not 1 <= order <= 10000:
        raise ValueError("Mission order must be between 1 and 10000.")
    missions.append({"id": mid, "name": name, "mission_file": str(mission_file).strip()[:500],
                     "order": order, "status": status, "notes": str(notes).strip()[:1000]})
    return mid

def add_link(data, source_id, target_id, condition="Complete"):
    links = data.setdefault("links", [])
    if len(links) >= MAX_LINKS:
        raise ValueError(f"Limit: {MAX_LINKS} campaign links.")
    known = {m["id"] for m in data.get("missions", [])}
    if source_id not in known or target_id not in known or source_id == target_id:
        raise ValueError("Choose two different existing missions.")
    condition = str(condition).strip()
    if not condition or len(condition) > 160:
        raise ValueError("Branch condition must contain 1–160 characters.")
    item = {"from": source_id, "to": target_id, "condition": condition}
    if item in links:
        raise ValueError("That campaign link already exists.")
    links.append(item)

def validate_campaign(data):
    issues = []
    if not isinstance(data, dict) or data.get("format") != FORMAT:
        return ["Not an IGI Community Studio campaign."]
    if data.get("version") != VERSION:
        issues.append("Unsupported campaign version.")
    missions = data.get("missions")
    if not isinstance(missions, list) or len(missions) > MAX_MISSIONS:
        return issues + [f"missions must be a list of up to {MAX_MISSIONS} entries."]
    ids, names = set(), set()
    for mission in missions:
        if not isinstance(mission, dict):
            issues.append("Each mission must be an object."); continue
        mid, name = mission.get("id"), mission.get("name")
        if not isinstance(mid, str) or not mid or mid in ids:
            issues.append("Mission IDs must be unique non-empty text.")
        ids.add(mid)
        if not isinstance(name, str) or not name.strip() or name.casefold() in names:
            issues.append("Mission names must be unique and non-empty.")
        if isinstance(name, str): names.add(name.casefold())
        if mission.get("status") not in ("Planned", "In Design", "Ready", "Complete"):
            issues.append(f"Mission {name or mid} has an invalid status.")
        if not isinstance(mission.get("order"), int) or not 1 <= mission["order"] <= 10000:
            issues.append(f"Mission {name or mid} has an invalid order.")
        if not isinstance(mission.get("mission_file", ""), str) or not isinstance(mission.get("notes", ""), str):
            issues.append(f"Mission {name or mid} has invalid text fields.")
    layout = data.get("layout", {})
    if not isinstance(layout, dict):
        issues.append("layout must be an object mapping mission IDs to [x, y] positions.")
    else:
        known_ids = {mission.get("id") for mission in missions if isinstance(mission, dict)}
        if len(layout) > MAX_MISSIONS:
            issues.append(f"layout may contain at most {MAX_MISSIONS} mission positions.")
        for mid, position in layout.items():
            if mid not in known_ids:
                issues.append("Layout references a missing mission.")
                continue
            if (not isinstance(position, (list, tuple)) or len(position) != 2
                    or any(isinstance(v, bool) or not isinstance(v, (int, float))
                           or not math.isfinite(v) or abs(v) > 100000 for v in position)):
                issues.append(f"Mission {mid} has an invalid graph position.")
    links = data.get("links")
    if not isinstance(links, list) or len(links) > MAX_LINKS:
        return issues + [f"links must be a list of up to {MAX_LINKS} entries."]
    seen = set()
    for link in links:
        if not isinstance(link, dict):
            issues.append("Each campaign link must be an object."); continue
        a, b, condition = link.get("from"), link.get("to"), link.get("condition")
        if a not in ids or b not in ids or a == b:
            issues.append("A campaign link references a missing or identical mission.")
        if not isinstance(condition, str) or not condition.strip() or len(condition) > 160:
            issues.append("Campaign link conditions must contain 1–160 characters.")
        key = (a, b, condition)
        if key in seen: issues.append("Duplicate campaign link.")
        seen.add(key)
    return issues

def save_campaign(data, destination):
    issues = validate_campaign(data)
    if issues: raise ValueError("; ".join(issues))
    path = Path(destination).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return str(path)

def load_campaign(source):
    data = json.loads(Path(source).expanduser().read_text(encoding="utf-8"))
    issues = validate_campaign(data)
    if issues: raise ValueError("; ".join(issues))
    return data

def export_campaign_brief(data, destination):
    issues = validate_campaign(data)
    if issues: raise ValueError("; ".join(issues))
    names = {m["id"]: m["name"] for m in data["missions"]}
    lines = ["# " + data["title"], "", data.get("description", ""), "", "## Mission sequence"]
    for mission in sorted(data["missions"], key=lambda m: (m["order"], m["name"].casefold())):
        lines.append(f"- **{mission['order']}. {mission['name']}** — {mission['status']}")
        if mission.get("mission_file"): lines.append(f"  - Mission design: {mission['mission_file']}")
        if mission.get("notes"): lines.append(f"  - {mission['notes']}")
    lines += ["", "## Campaign branches"]
    for link in data["links"]:
        lines.append(f"- {names[link['from']]} → {names[link['to']]} — {link['condition']}")
    lines += ["", "---", "Planning document generated by IGI Community Studio. Not a compiled game campaign."]
    path = Path(destination).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)
