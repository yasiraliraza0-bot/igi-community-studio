from modules.mission_map import create_template, add_objective
from modules.mission_creation_suite import (
 build_mission_health_report, build_connectivity_report, build_objective_coverage_report,
 auto_arrange_map, clone_map_variant, validate_map_folder, compare_mission_maps,
 export_mission_dossier, export_validation_csv,
)

def test_health_and_objective_coverage():
 d=create_template("Linear"); add_objective(d,"Complete task",zone_id="Z2")
 d["objectives"][0]["status"]="Done"
 h=build_mission_health_report(d); c=build_objective_coverage_report(d)
 assert h["progress_percent"]==100 and c["assigned"]==1

def test_connectivity_reports_unreachable_and_isolated():
 d=create_template("Linear")
 d["zones"].append({"id":"Z9","name":"Unused","type":"Area","x":0,"y":0,"notes":""})
 r=build_connectivity_report(d)
 assert "Unused" in r["unreachable_zones"]

def test_auto_layout_and_variant_do_not_mutate_source():
 d=create_template("Branching"); before=[(z["x"],z["y"]) for z in d["zones"]]
 arranged=auto_arrange_map(d,2); variant=clone_map_variant(d,"Alternate Draft")
 assert [(z["x"],z["y"]) for z in d["zones"]]==before
 assert arranged["zones"]!=d["zones"] and variant["title"]=="Alternate Draft"

def test_folder_validation_and_csv(tmp_path):
 good=create_template("Linear")
 (tmp_path/"good.json").write_text(__import__("json").dumps(good))
 (tmp_path/"bad.json").write_text("{")
 report=validate_map_folder(tmp_path)
 assert report["valid"]==1 and report["invalid"]==1
 out=tmp_path/"report.csv"; export_validation_csv(report,out); assert out.exists()

def test_map_comparison_and_dossier(tmp_path):
 a=create_template("Linear"); b=clone_map_variant(a,"Variant")
 result=compare_mission_maps(a,b)
 assert result["same_zone_names"] and result["same_objectives"]
 out=tmp_path/"dossier.html"; export_mission_dossier(a,out)
 assert "Mission planning dossier" in out.read_text()
