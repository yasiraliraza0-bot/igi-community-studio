import json
import pytest
from modules.mission_review import (
    new_review, add_case, update_case, remove_case, validate_review,
    review_summary, save_review, load_review, export_review_csv
)


def test_review_case_lifecycle_and_summary():
    data = new_review("Test Mission")
    case_id = add_case(data, "Check objective completion", status="Failed", severity="High")
    update_case(data, case_id, observed="Objective did not complete", notes="Reproducible")
    assert review_summary(data)["unresolved"] == 1
    assert remove_case(data, case_id)
    assert review_summary(data)["total"] == 0


def test_json_round_trip_and_csv_export(tmp_path):
    data = new_review("Bridge Mission")
    add_case(data, "Check route marker", expected="Marker is visible", status="Passed")
    path = tmp_path / "review.json"
    save_review(data, path)
    assert load_review(path) == data
    csv_path = tmp_path / "review.csv"
    export_review_csv(data, csv_path)
    assert "Check route marker" in csv_path.read_text(encoding="utf-8-sig")


def test_invalid_values_and_duplicate_ids_are_rejected():
    data = new_review("Mission")
    add_case(data, "Case A")
    data["cases"].append(dict(data["cases"][0]))
    assert any("unique" in issue for issue in validate_review(data))
    with pytest.raises(ValueError):
        add_case(data, "Case B")
