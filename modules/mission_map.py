"""Visual mission-map planning data helpers. This is metadata, not a game map compiler."""
import html
import json
from pathlib import Path

FORMAT = "igi-community-mission-map"
VERSION = 1
ZONE_TYPES = ("Start", "Objective", "Extraction", "Checkpoint", "Area", "Support", "Other")
MAX_ZONES = 100
MAX_CONNECTIONS = 300

def new_map(title="Untitled Mission Map"):
    return {"format": FORMAT, "version": VERSION, "title": str(title).strip()[:120] or "Untitled Mission Map",
            "zones": [], "connections": [], "objectives": []}

def add_zone(data, name, zone_type="Area", x=120, y=100, notes=""):
    if not isinstance(data, dict) or data.get("format") != FORMAT:
        raise ValueError("Invalid mission map document.")
    if len(data.get("zones", [])) >= MAX_ZONES:
        raise ValueError(f"Limit: {MAX_ZONES} zones per map.")
    name = str(name).strip()
    if not name or len(name) > 80:
        raise ValueError("Zone name must contain 1–80 characters.")
    if zone_type not in ZONE_TYPES:
        raise ValueError("Unknown zone type.")
    if any(z.get("name", "").casefold() == name.casefold() for z in data["zones"]):
        raise ValueError("Zone names must be unique.")
    zone_id = "Z" + str(max([int(z["id"][1:]) for z in data["zones"] if str(z.get("id","")).startswith("Z") and str(z["id"])[1:].isdigit()] or [0]) + 1)
    data["zones"].append({"id": zone_id, "name": name, "type": zone_type,
                          "x": max(0, min(4000, int(x))), "y": max(0, min(4000, int(y))),
                          "notes": str(notes).strip()[:1000]})
    return zone_id

def add_connection(data, source_id, target_id, label=""):
    if len(data.get("connections", [])) >= MAX_CONNECTIONS:
        raise ValueError(f"Limit: {MAX_CONNECTIONS} connections per map.")
    known = {z["id"] for z in data.get("zones", [])}
    if source_id not in known or target_id not in known or source_id == target_id:
        raise ValueError("Choose two different existing zones.")
    item = {"from": source_id, "to": target_id, "label": str(label).strip()[:100]}
    if item in data["connections"]:
        raise ValueError("That connection already exists.")
    data["connections"].append(item)


def create_template(template_name):
    templates = {
        "Linear": [("Start Area", "Start"), ("Primary Objective", "Objective"), ("Extraction", "Extraction")],
        "Branching": [("Start Area", "Start"), ("Main Objective", "Objective"), ("Optional Area", "Area"), ("Extraction", "Extraction")],
        "Exploration": [("Entry Area", "Start"), ("Checkpoint", "Checkpoint"), ("Discovery Area", "Area"), ("Exit Area", "Extraction")],
    }
    if template_name not in templates:
        raise ValueError("Unknown mission map template.")
    data = new_map(template_name + " Mission Plan")
    for index, (name, kind) in enumerate(templates[template_name]):
        add_zone(data, name, kind, 100 + (index % 2) * 250, 100 + index * 145)
    ids = [z["id"] for z in data["zones"]]
    if template_name == "Branching":
        add_connection(data, ids[0], ids[1], "main progression")
        add_connection(data, ids[1], ids[3], "direct route")
        add_connection(data, ids[1], ids[2], "optional route")
        add_connection(data, ids[2], ids[3], "rejoin")
    else:
        for index in range(len(ids) - 1):
            add_connection(data, ids[index], ids[index + 1], "planned progression")
    return data

def add_objective(data, title, category="Primary", priority="Normal", status="Planned", zone_id=""):
    if len(data.setdefault("objectives", [])) >= 200:
        raise ValueError("Limit: 200 objectives per mission map.")
    title = str(title).strip()
    if not title or len(title) > 160:
        raise ValueError("Objective title must contain 1–160 characters.")
    if category not in ("Primary", "Secondary", "Optional", "Narrative"):
        raise ValueError("Unknown objective category.")
    if priority not in ("Low", "Normal", "High") or status not in ("Planned", "In Design", "Ready", "Done"):
        raise ValueError("Unknown objective priority or status.")
    known = {z["id"] for z in data.get("zones", [])}
    if zone_id and zone_id not in known:
        raise ValueError("Objective references an unknown zone.")
    oid = "O" + str(max([int(o["id"][1:]) for o in data["objectives"] if str(o.get("id","")).startswith("O") and str(o["id"])[1:].isdigit()] or [0]) + 1)
    data["objectives"].append({"id": oid, "title": title, "category": category, "priority": priority,
                               "status": status, "zone_id": zone_id or "", "notes": ""})
    return oid

def validate_map(data):
    issues = []
    if not isinstance(data, dict) or data.get("format") != FORMAT:
        return ["Not an IGI Community Studio mission map."]
    if data.get("version") != VERSION:
        issues.append("Unsupported mission map version.")
    zones, connections = data.get("zones"), data.get("connections")
    if not isinstance(zones, list) or len(zones) > MAX_ZONES:
        return issues + [f"zones must be a list of up to {MAX_ZONES} entries."]
    ids, names = set(), set()
    for zone in zones:
        if not isinstance(zone, dict):
            issues.append("Each zone must be an object."); continue
        zid, name = zone.get("id"), zone.get("name")
        if not isinstance(zid, str) or not zid or zid in ids:
            issues.append("Zone IDs must be unique non-empty text.")
        ids.add(zid)
        if not isinstance(name, str) or not name.strip() or name.casefold() in names:
            issues.append("Zone names must be unique and non-empty.")
        if isinstance(name, str): names.add(name.casefold())
        if zone.get("type") not in ZONE_TYPES:
            issues.append(f"Zone {name or zid} has an unknown type.")
        for axis in ("x", "y"):
            if not isinstance(zone.get(axis), int) or not 0 <= zone[axis] <= 4000:
                issues.append(f"Zone {name or zid} has an invalid {axis} position.")
        if not isinstance(zone.get("notes", ""), str):
            issues.append(f"Zone {name or zid} notes must be text.")
    if not isinstance(connections, list) or len(connections) > MAX_CONNECTIONS:
        return issues + [f"connections must be a list of up to {MAX_CONNECTIONS} entries."]
    seen = set()
    for edge in connections:
        if not isinstance(edge, dict):
            issues.append("Each connection must be an object."); continue
        a, b = edge.get("from"), edge.get("to")
        if a not in ids or b not in ids or a == b:
            issues.append("A connection references a missing or identical zone.")
        key = (a, b, edge.get("label", ""))
        if key in seen: issues.append("Duplicate zone connection.")
        seen.add(key)
    objectives = data.get("objectives", [])
    if not isinstance(objectives, list) or len(objectives) > 200:
        issues.append("objectives must be a list of up to 200 entries.")
    else:
        objective_ids = set()
        for objective in objectives:
            if not isinstance(objective, dict):
                issues.append("Each objective must be an object."); continue
            oid, title = objective.get("id"), objective.get("title")
            if not isinstance(oid, str) or not oid or oid in objective_ids:
                issues.append("Objective IDs must be unique non-empty text.")
            objective_ids.add(oid)
            if not isinstance(title, str) or not title.strip() or len(title) > 160:
                issues.append("Objective titles must contain 1–160 characters.")
            if objective.get("category") not in ("Primary", "Secondary", "Optional", "Narrative"):
                issues.append("An objective has an invalid category.")
            if objective.get("priority") not in ("Low", "Normal", "High"):
                issues.append("An objective has an invalid priority.")
            if objective.get("status") not in ("Planned", "In Design", "Ready", "Done"):
                issues.append("An objective has an invalid status.")
            zone_id = objective.get("zone_id", "")
            if zone_id and zone_id not in ids:
                issues.append(f"Objective {title or oid} references a missing zone.")
    return issues

def save_map(data, destination):
    issues = validate_map(data)
    if issues: raise ValueError("; ".join(issues))
    path = Path(destination).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return str(path)

def load_map(source):
    data = json.loads(Path(source).expanduser().read_text(encoding="utf-8"))
    if isinstance(data, dict): data.setdefault("objectives", [])
    issues = validate_map(data)
    if issues: raise ValueError("; ".join(issues))
    return data

def export_map_svg(data, destination):
    issues = validate_map(data)
    if issues: raise ValueError("; ".join(issues))
    width = max(900, max((z["x"] for z in data["zones"]), default=0) + 260)
    height = max(620, max((z["y"] for z in data["zones"]), default=0) + 150)
    by_id = {z["id"]: z for z in data["zones"]}
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="#101923"/>',
             '<defs><pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M 32 0 L 0 0 0 32" fill="none" stroke="#26384a" stroke-width="1"/></pattern></defs>',
             '<rect width="100%" height="100%" fill="url(#grid)"/>',
             f'<text x="28" y="38" fill="#eaf2fc" font-family="Segoe UI, sans-serif" font-size="22" font-weight="bold">{html.escape(data["title"])}</text>']
    for edge in data["connections"]:
        a, b = by_id[edge["from"]], by_id[edge["to"]]
        x1, y1, x2, y2 = a["x"]+85, a["y"]+35, b["x"]+85, b["y"]+35
        lines.append(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="#5d9dcc" stroke-width="3" fill="none"/>')
        if edge.get("label"):
            lines.append(f'<text x="{(x1+x2)//2}" y="{(y1+y2)//2-8}" fill="#b9d8f0" font-family="Segoe UI" font-size="12">{html.escape(edge["label"])}</text>')
    for z in data["zones"]:
        color = {"Start":"#267b68","Objective":"#246ca5","Extraction":"#986d2d","Checkpoint":"#6853a0"}.get(z["type"], "#344a60")
        lines.append(f'<rect x="{z["x"]}" y="{z["y"]}" width="170" height="70" rx="10" fill="{color}" stroke="#9bbbd5" stroke-width="1.5"/>')
        lines.append(f'<text x="{z["x"]+12}" y="{z["y"]+28}" fill="#ffffff" font-family="Segoe UI" font-size="14" font-weight="bold">{html.escape(z["name"])}</text>')
        lines.append(f'<text x="{z["x"]+12}" y="{z["y"]+50}" fill="#d6e5f2" font-family="Segoe UI" font-size="11">{html.escape(z["type"])}</text>')
    lines.append("</svg>")
    path = Path(destination).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    return str(path)

def export_objectives_csv(data, destination):
    import csv
    issues = validate_map(data)
    if issues: raise ValueError("; ".join(issues))
    path = Path(destination).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    zone_names = {z["id"]: z["name"] for z in data["zones"]}
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=["id", "title", "category", "priority", "status", "zone", "notes"])
        writer.writeheader()
        for item in data.get("objectives", []):
            writer.writerow({"id": item["id"], "title": item["title"], "category": item["category"],
                             "priority": item["priority"], "status": item["status"],
                             "zone": zone_names.get(item.get("zone_id", ""), ""), "notes": item.get("notes", "")})
    return str(path)

def export_mission_brief(data, destination):
    issues = validate_map(data)
    if issues: raise ValueError("; ".join(issues))
    zones = {z["id"]: z for z in data["zones"]}
    lines = ["# " + data["title"], "", "## Mission zones"]
    for zone in data["zones"]:
        lines.append(f"- **{zone['name']}** ({zone['type']}) — {zone.get('notes', '')}")
    lines += ["", "## Connections"]
    for edge in data["connections"]:
        lines.append(f"- {zones[edge['from']]['name']} → {zones[edge['to']]['name']} — {edge.get('label', '')}")
    lines += ["", "## Objectives"]
    for objective in data.get("objectives", []):
        zone = zones.get(objective.get("zone_id", ""), {})
        suffix = f" — Zone: {zone.get('name')}" if zone else ""
        lines.append(f"- [{objective['status']}] **{objective['title']}** ({objective['category']}, {objective['priority']}){suffix}")
        if objective.get("notes"): lines.append(f"  - {objective['notes']}")
    lines += ["", "---", "Planning document generated by IGI Community Studio. Not a compiled game mission."]
    path = Path(destination).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)
