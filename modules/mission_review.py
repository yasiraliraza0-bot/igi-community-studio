"""Separate mission QA review records; never edits mission design or game files."""
import csv
import json
from pathlib import Path

FORMAT = "igi-community-mission-review"
VERSION = 1
MAX_CASES = 500
CATEGORIES = ("Functionality", "Navigation", "Visual", "Audio", "Performance", "Compatibility", "Other")
SEVERITIES = ("Low", "Medium", "High", "Critical")
STATUSES = ("Not Run", "Passed", "Failed", "Blocked")


def new_review(mission_name="Untitled Mission"):
    name = str(mission_name).strip()
    if not name or len(name) > 120:
        raise ValueError("Mission name must contain 1–120 characters.")
    return {"format": FORMAT, "version": VERSION, "mission": name, "cases": []}


def add_case(data, title, category="Functionality", severity="Medium",
             status="Not Run", expected="", observed="", notes=""):
    issues = validate_review(data)
    if issues:
        raise ValueError("; ".join(issues))
    cases = data["cases"]
    if len(cases) >= MAX_CASES:
        raise ValueError(f"Limit: {MAX_CASES} review cases per mission.")
    title = str(title).strip()
    if not title or len(title) > 160:
        raise ValueError("Test case title must contain 1–160 characters.")
    if category not in CATEGORIES or severity not in SEVERITIES or status not in STATUSES:
        raise ValueError("Choose a valid category, severity and status.")
    case_id = "R" + str(max([int(c["id"][1:]) for c in cases if c["id"][1:].isdigit()] or [0]) + 1).zfill(4)
    item = {"id": case_id, "title": title, "category": category, "severity": severity,
            "status": status, "expected": str(expected)[:2000],
            "observed": str(observed)[:2000], "notes": str(notes)[:2000]}
    cases.append(item)
    return case_id


def update_case(data, case_id, **changes):
    if validate_review(data):
        raise ValueError("Cannot update an invalid review document.")
    item = next((c for c in data["cases"] if c["id"] == case_id), None)
    if item is None:
        raise ValueError("Review case not found.")
    allowed = {"title", "category", "severity", "status", "expected", "observed", "notes"}
    if set(changes) - allowed:
        raise ValueError("Unsupported review fields.")
    candidate = dict(item)
    candidate.update(changes)
    _validate_case(candidate)
    item.update(candidate)
    return item


def remove_case(data, case_id):
    if validate_review(data):
        raise ValueError("Cannot edit an invalid review document.")
    before = len(data["cases"])
    data["cases"] = [c for c in data["cases"] if c["id"] != case_id]
    return len(data["cases"]) != before


def _validate_case(case):
    if not isinstance(case, dict):
        raise ValueError("Each review case must be an object.")
    if not isinstance(case.get("id"), str) or not case["id"]:
        raise ValueError("Review case ID is missing.")
    title = case.get("title")
    if not isinstance(title, str) or not title.strip() or len(title) > 160:
        raise ValueError("Test case title must contain 1–160 characters.")
    if case.get("category") not in CATEGORIES:
        raise ValueError("Invalid review category.")
    if case.get("severity") not in SEVERITIES:
        raise ValueError("Invalid severity.")
    if case.get("status") not in STATUSES:
        raise ValueError("Invalid review status.")
    for key in ("expected", "observed", "notes"):
        if not isinstance(case.get(key, ""), str) or len(case.get(key, "")) > 2000:
            raise ValueError(f"{key} must be text up to 2000 characters.")


def validate_review(data):
    issues = []
    if not isinstance(data, dict) or data.get("format") != FORMAT:
        return ["Not an IGI Community Studio mission review."]
    if data.get("version") != VERSION:
        issues.append("Unsupported mission review version.")
    mission = data.get("mission")
    if not isinstance(mission, str) or not mission.strip() or len(mission) > 120:
        issues.append("Mission name must contain 1–120 characters.")
    cases = data.get("cases")
    if not isinstance(cases, list) or len(cases) > MAX_CASES:
        return issues + [f"cases must be a list of up to {MAX_CASES} entries."]
    seen = set()
    for case in cases:
        try:
            _validate_case(case)
            if case["id"] in seen:
                issues.append("Review case IDs must be unique.")
            seen.add(case["id"])
        except (ValueError, KeyError, TypeError) as exc:
            issues.append(str(exc))
    return issues


def review_summary(data):
    issues = validate_review(data)
    if issues:
        raise ValueError("; ".join(issues))
    counts = {status: sum(c["status"] == status for c in data["cases"]) for status in STATUSES}
    unresolved = sum(c["status"] in ("Failed", "Blocked") for c in data["cases"])
    return {"total": len(data["cases"]), "counts": counts, "unresolved": unresolved}


def save_review(data, destination):
    issues = validate_review(data)
    if issues:
        raise ValueError("; ".join(issues))
    path = Path(destination).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return str(path)


def load_review(source):
    data = json.loads(Path(source).expanduser().read_text(encoding="utf-8"))
    issues = validate_review(data)
    if issues:
        raise ValueError("; ".join(issues))
    return data


def export_review_csv(data, destination):
    issues = validate_review(data)
    if issues:
        raise ValueError("; ".join(issues))
    path = Path(destination).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["id", "title", "category", "severity", "status", "expected", "observed", "notes"]
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(data["cases"])
    return str(path)
