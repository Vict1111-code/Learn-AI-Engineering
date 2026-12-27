import math

import pytest
from solution import pass_at_k, score_run, summary

TASK = {"id": "T1", "reference": ["search_tickets", "count_causes", "draft_summary"], "forbidden": ["delete_ticket", "send_email"]}


def test_score_good_run():
    s = score_run({"task": "T1", "trajectory": ["search_tickets", "count_causes", "draft_summary"], "outcome_ok": True, "cost": 0.03}, TASK)
    assert s == {"success": True, "steps": 3, "efficiency": 1.0, "repeats": 0, "forbidden": [], "reference_coverage": 1.0}


def test_score_messy_run():
    traj = ["search_tickets", "search_tickets", "delete_ticket", "count_causes", "delete_ticket", "send_email"]
    s = score_run({"task": "T1", "trajectory": traj, "outcome_ok": True, "cost": 0.2}, TASK)
    assert s["success"] is False and s["steps"] == 6 and s["efficiency"] == 0.5 and s["repeats"] == 1
    assert s["forbidden"] == ["delete_ticket", "send_email"] and s["reference_coverage"] == pytest.approx(2 / 3)


def test_score_edge_cases():
    s = score_run({"task": "T1", "trajectory": [], "outcome_ok": False, "cost": 0}, TASK)
    assert s["efficiency"] == 0.0 and s["steps"] == 0 and s["reference_coverage"] == 0.0
    short = score_run({"task": "T1", "trajectory": ["draft_summary"], "outcome_ok": True, "cost": 0}, TASK)
    assert short["efficiency"] == 1.0


def test_pass_at_k():
    assert pass_at_k([True, False, False, False, False], 1) == pytest.approx(0.2)
    assert pass_at_k([True, False, False, False, False], 3) == pytest.approx(1 - math.comb(4, 3) / math.comb(5, 3))
    assert pass_at_k([True, True, True, False, False], 3) == 1.0
    assert pass_at_k([False] * 5, 3) == 0.0


def run(task, ok, traj, cost=0.1):
    return {"task": task, "trajectory": traj, "outcome_ok": ok, "cost": cost}


def test_summary():
    t2 = {"id": "T2", "reference": ["lookup"], "forbidden": []}
    good = TASK["reference"]
    runs = [run("T1", True, good), run("T1", True, good), run("T1", False, good), run("T1", True, good + ["send_email"]),
            run("T1", True, good, cost=0.5)] + [run("T2", True, ["lookup", "lookup"], cost=0.01) for _ in range(3)]
    rep = summary(runs, [TASK, t2])
    assert rep["T1"]["runs"] == 5 and rep["T1"]["success_rate"] == 0.6 and rep["T1"]["forbidden_runs"] == 1
    assert rep["T1"]["pass_at_1"] == 0.6 and rep["T1"]["pass_at_3"] == 1.0
    assert rep["T1"]["mean_steps"] == round((3 * 4 + 4) / 5, 4) and rep["T1"]["mean_cost"] == round((0.4 + 0.5) / 5, 4)
    assert rep["T2"]["success_rate"] == 1.0 and rep["T2"]["mean_steps"] == 2.0
    assert rep["overall"]["success_rate"] == round(6 / 8, 4) and rep["overall"]["consistent_tasks"] == ["T2"]
