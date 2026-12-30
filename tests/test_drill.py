import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rotation_drill import make_drill, grade, scan_residuals


def test_fake_keys_labeled():
    drill = make_drill(1)
    assert all(s["fake_key"].startswith("FAKE-DRILL-KEY-") for s in drill["scenarios"])
    assert len(drill["scenarios"]) == 4


def test_perfect_grade():
    answers = {s["id"]: {"actions_done": s["required_actions"], "minutes_to_revoke": 5}
               for s in make_drill(1)["scenarios"]}
    assert grade(answers)["total_score"] == 100


def test_empty_grade_zero():
    assert grade({})["total_score"] == 0


def test_scan_finds_residual(tmp_path):
    key = make_drill(7)["scenarios"][0]["fake_key"]
    (tmp_path / "log.txt").write_text(f"leaked {key}", encoding="utf-8")
    hits = scan_residuals(tmp_path, [key])
    assert len(hits) == 1
    assert scan_residuals(tmp_path, ["FAKE-DRILL-KEY-notthere"]) == []
