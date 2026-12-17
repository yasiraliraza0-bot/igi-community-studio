"""Mission and campaign design-document helpers; no game-file compilation."""
import json
from pathlib import Path

FORMAT = "igi-community-design"
VERSION = 1

def build_design(title, campaign, setting, summary, missions_text, objectives_text, story_text, flow_text=""):
    missions = [x.strip() for x in missions_text.splitlines() if x.strip()]
    objectives = [x.strip() for x in objectives_text.splitlines() if x.strip()]
    beats = [x.strip() for x in story_text.splitlines() if x.strip()]
    flow = []
    for line in flow_text.splitlines():
        if not line.strip():
            continue
        parts = [part.strip() for part in line.split("|", 2)]
        if len(parts) != 3 or not all(parts):
            raise ValueError("Flow links must use: Source mission | condition | Destination mission.")
        flow.append({"from": parts[0], "condition": parts[1], "to": parts[2]})
    if len(flow) > 200:
        raise ValueError("Limit: 200 mission flow links.")
    if not title.strip():
        raise ValueError("Mission title is required.")
    if not missions:
        missions = [title.strip()]
    if len(missions) > 50 or len(objectives) > 100 or len(beats) > 100:
        raise ValueError("Limit: 50 missions and 100 objectives or story beats.")
    return {
        "format": FORMAT, "version": VERSION, "document_type": "campaign",
        "title": title.strip()[:120], "campaign": campaign.strip()[:120],
        "setting": setting.strip()[:500], "summary": summary.strip()[:3000],
        "missions": missions, "objectives": objectives, "story_beats": beats, "flow": flow
    }

def validate_design(data):
    issues = []
    if not isinstance(data, dict) or data.get("format") != FORMAT:
        return ["Not an IGI Community Studio design document."]
    if data.get("version") != VERSION:
        issues.append("Unsupported design document version.")
    if not isinstance(data.get("title"), str) or not data["title"].strip():
        issues.append("Mission title is missing.")
    for key, limit in (("missions", 50), ("objectives", 100), ("story_beats", 100)):
        value = data.get(key)
        if not isinstance(value, list) or len(value) > limit or any(not isinstance(x, str) for x in value):
            issues.append(f"{key} must be a list of up to {limit} text entries.")
    missions = data.get("missions", [])
    flow = data.get("flow", [])
    if not isinstance(flow, list) or len(flow) > 200:
        issues.append("flow must be a list of up to 200 links.")
    else:
        known = set(missions) if isinstance(missions, list) else set()
        seen = set()
        for link in flow:
            if not isinstance(link, dict):
                issues.append("Each flow link must be an object.")
                continue
            source, condition, target = link.get("from"), link.get("condition"), link.get("to")
            if not all(isinstance(x, str) and x.strip() for x in (source, condition, target)):
                issues.append("Each flow link needs source, condition and destination text.")
                continue
            if source not in known or target not in known:
                issues.append(f"Flow link references an unknown mission: {source} → {target}.")
            key = (source, condition, target)
            if key in seen:
                issues.append(f"Duplicate flow link: {source} → {target}.")
            seen.add(key)
    return issues

def export_flowchart(data, destination):
    issues = validate_design(data)
    if issues:
        raise ValueError("; ".join(issues))
    missions = data["missions"]
    ids = {name: f"M{index + 1}" for index, name in enumerate(missions)}
    lines = ["flowchart TD"]
    for name in missions:
        safe_label = name.replace('"', "'").replace("[", "(").replace("]", ")")
        lines.append(f'    {ids[name]}["{safe_label}"]')
    for link in data.get("flow", []):
        condition = link["condition"].replace('"', "'").replace("[", "(").replace("]", ")")
        lines.append(f'    {ids[link["from"]]} -->|{condition}| {ids[link["to"]]}')
    if not data.get("flow"):
        lines.append("    %% No branching links defined; missions are listed in campaign order.")
        for index in range(len(missions) - 1):
            lines.append(f"    {ids[missions[index]]} --> {ids[missions[index + 1]]}")
    path = Path(destination).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)

def save_design(data, destination):
    issues = validate_design(data)
    if issues:
        raise ValueError("; ".join(issues))
    path = Path(destination).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return str(path)

def load_design(source):
    data = json.loads(Path(source).expanduser().read_text(encoding="utf-8"))
    issues = validate_design(data)
    if issues:
        raise ValueError("; ".join(issues))
    return data

def export_markdown(data, destination):
    issues = validate_design(data)
    if issues:
        raise ValueError("; ".join(issues))
    lines = ["# " + data["title"], "", "**Campaign:** " + (data.get("campaign") or "Standalone"),
             "", "## Setting", data.get("setting", ""), "", "## Summary", data.get("summary", ""),
             "", "## Mission order"]
    lines.extend(f"{i}. {item}" for i, item in enumerate(data["missions"], 1))
    lines += ["", "## Objectives"]
    lines.extend(f"- {item}" for item in data["objectives"])
    lines += ["", "## Story beats"]
    lines.extend(f"- {item}" for item in data["story_beats"])
    lines += ["", "## Mission flow"]
    if data.get("flow"):
        lines.extend(f"- {link['from']} — **{link['condition']}** → {link['to']}" for link in data["flow"])
    else:
        lines.append("No branching links defined; use the mission order above.")
    lines += ["", "---", "Design document created with IGI Community Studio. This is planning material, not a compiled game mission."]
    path = Path(destination).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)
