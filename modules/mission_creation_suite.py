"""Mission creation analytics and planning utilities; never compiles game files."""
import html, json
from pathlib import Path
from collections import deque
from modules.mission_map import validate_map, new_map

def _checked(data):
    issues=validate_map(data)
    if issues: raise ValueError("; ".join(issues))
    return data

def build_mission_health_report(data):
    _checked(data)
    zones=data["zones"]; objectives=data.get("objectives",[])
    types={}
    for z in zones: types[z["type"]]=types.get(z["type"],0)+1
    done=sum(x["status"]=="Done" for x in objectives)
    ready=sum(x["status"]=="Ready" for x in objectives)
    return {"title":data["title"],"zone_count":len(zones),"connection_count":len(data["connections"]),
      "objective_count":len(objectives),"zone_types":types,"completed_objectives":done,
      "ready_objectives":ready,"progress_percent":round(done*100/len(objectives)) if objectives else 0,
      "issues":[]}

def build_connectivity_report(data):
    _checked(data)
    zones={z["id"]:z for z in data["zones"]}
    adjacency={zid:[] for zid in zones}
    incoming={zid:0 for zid in zones}
    for edge in data["connections"]:
        adjacency[edge["from"]].append(edge["to"]); incoming[edge["to"]]+=1
    starts=[zid for zid,z in zones.items() if z["type"]=="Start"]
    reachable=set(starts); queue=deque(starts)
    while queue:
        cur=queue.popleft()
        for nxt in adjacency[cur]:
            if nxt not in reachable: reachable.add(nxt); queue.append(nxt)
    isolated=[z["name"] for zid,z in zones.items() if not adjacency[zid] and incoming[zid]==0]
    unreachable=[z["name"] for zid,z in zones.items() if starts and zid not in reachable]
    no_start=not starts
    return {"start_zones":[zones[x]["name"] for x in starts],
      "reachable_zones":[zones[x]["name"] for x in zones if x in reachable],
      "unreachable_zones":unreachable,"isolated_zones":isolated,
      "has_start":not no_start,"all_reachable":bool(starts) and len(reachable)==len(zones),
      "directed_connections":len(data["connections"])}

def build_objective_coverage_report(data):
    _checked(data)
    zones={z["id"]:z["name"] for z in data["zones"]}
    rows=[{"id":o["id"],"title":o["title"],"status":o["status"],
      "category":o["category"],"zone":zones.get(o.get("zone_id",""),"Unassigned"),
      "assigned":bool(o.get("zone_id"))} for o in data.get("objectives",[])]
    return {"rows":rows,"assigned":sum(x["assigned"] for x in rows),
      "unassigned":sum(not x["assigned"] for x in rows),
      "by_status":{s:sum(x["status"]==s for x in rows) for s in ("Planned","In Design","Ready","Done")}}

def auto_arrange_map(data, columns=3, horizontal_gap=260, vertical_gap=170):
    _checked(data)
    if not 1<=columns<=10: raise ValueError("Columns must be between 1 and 10.")
    result=json.loads(json.dumps(data))
    for index,zone in enumerate(result["zones"]):
        zone["x"]=100+(index%columns)*horizontal_gap
        zone["y"]=100+(index//columns)*vertical_gap
    return result

def clone_map_variant(data, title):
    _checked(data)
    name=str(title).strip()
    if not name or len(name)>120: raise ValueError("Variant title must contain 1–120 characters.")
    result=json.loads(json.dumps(data)); result["title"]=name
    return result

def validate_map_folder(folder):
    root=Path(folder).expanduser().resolve()
    if not root.is_dir(): raise NotADirectoryError(str(root))
    rows=[]
    for path in sorted(root.glob("*.json")):
        try:
            data=json.loads(path.read_text(encoding="utf-8"))
            issues=validate_map(data)
            rows.append({"file":path.name,"status":"Valid" if not issues else "Invalid",
                         "title":data.get("title","") if isinstance(data,dict) else "",
                         "zones":len(data.get("zones",[])) if isinstance(data,dict) and isinstance(data.get("zones",[]),list) else 0,
                         "issues":"; ".join(issues)})
        except Exception as exc:
            rows.append({"file":path.name,"status":"Unreadable","title":"","zones":0,"issues":str(exc)})
    return {"folder":str(root),"files":rows,"valid":sum(x["status"]=="Valid" for x in rows),
      "invalid":sum(x["status"]!="Valid" for x in rows)}

def compare_mission_maps(first, second):
    _checked(first); _checked(second)
    def signature(d):
        return {"zones":len(d["zones"]),"connections":len(d["connections"]),
          "objectives":len(d.get("objectives",[])),
          "zone_names":sorted(z["name"] for z in d["zones"]),
          "objective_titles":sorted(o["title"] for o in d.get("objectives",[]))}
    a,b=signature(first),signature(second)
    return {"first_title":first["title"],"second_title":second["title"],
      "first":a,"second":b,"same_zone_names":a["zone_names"]==b["zone_names"],
      "same_objectives":a["objective_titles"]==b["objective_titles"]}

def export_mission_dossier(data, destination):
    _checked(data)
    zones={z["id"]:z for z in data["zones"]}
    lines=["<!doctype html><html><head><meta charset='utf-8'><title>"+html.escape(data["title"])+"</title>",
      "<style>body{font-family:Segoe UI,Arial;background:#101923;color:#e8f0f8;margin:36px;max-width:1000px}section{background:#1b2a39;padding:18px;margin:14px 0;border-radius:10px}li{margin:8px 0}.muted{color:#a9bfd2}</style></head><body>",
      "<h1>"+html.escape(data["title"])+"</h1><p class='muted'>Mission planning dossier · IGI Community Studio</p>",
      "<section><h2>Overview</h2><p>"+str(len(data["zones"]))+" zones · "+str(len(data["connections"]))+" connections · "+str(len(data.get("objectives",[])))+" objectives</p></section>",
      "<section><h2>Zones</h2><ul>"]
    for z in data["zones"]:
        lines.append("<li><b>"+html.escape(z["name"])+"</b> — "+html.escape(z["type"])+"<br>"+html.escape(z.get("notes",""))+"</li>")
    lines += ["</ul></section><section><h2>Connections</h2><ul>"]
    for e in data["connections"]:
        lines.append("<li>"+html.escape(zones[e["from"]]["name"])+" → "+html.escape(zones[e["to"]]["name"])+" — "+html.escape(e.get("label",""))+"</li>")
    lines += ["</ul></section><section><h2>Objectives</h2><ul>"]
    for o in data.get("objectives",[]):
        lines.append("<li><b>"+html.escape(o["title"])+"</b> — "+html.escape(o["category"])+" / "+html.escape(o["status"])+" · "+html.escape(zones.get(o.get("zone_id",""),{}).get("name","Unassigned"))+"</li>")
    lines += ["</ul></section><p class='muted'>Planning document only. Not a compiled or operational game mission.</p></body></html>"]
    path=Path(destination).expanduser(); path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text("\n".join(lines),encoding="utf-8"); return str(path)

def export_validation_csv(report, destination):
    import csv
    path=Path(destination).expanduser(); path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",newline="",encoding="utf-8-sig") as stream:
        writer=csv.DictWriter(stream,fieldnames=["file","status","title","zones","issues"])
        writer.writeheader(); writer.writerows(report["files"])
    return str(path)
