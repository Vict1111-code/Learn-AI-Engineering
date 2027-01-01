import pytest
from solution import run_plan

CALLS = []


def count_tickets(week):
    CALLS.append("count_tickets")
    return {"top": "late", "region": "lagos", "total": 48}


def delivery_stats(region):
    CALLS.append("delivery_stats")
    if region == "kano":
        raise TimeoutError("stats service did not answer")
    return {"region": region, "late_share": 0.31}


def usual_rate(region):
    CALLS.append("usual_rate")
    return {"late_share": 0.09}


def summary(now, before):
    CALLS.append("summary")
    return {"text": f"late share {now} against {before}"}


TOOLS = {"count_tickets": count_tickets, "delivery_stats": delivery_stats, "usual_rate": usual_rate, "summary": summary}


def no_replan(*a):
    raise AssertionError("replan should not be called")


PLAN = [
    {"id": "s4", "tool": "summary", "args": {"now": "$s2.late_share", "before": "$s3.late_share"}, "needs": ["s2", "s3"], "expect": ["text"]},
    {"id": "s1", "tool": "count_tickets", "args": {"week": "W51"}, "expect": ["region"]},
    {"id": "s2", "tool": "delivery_stats", "args": {"region": "$s1.region"}, "needs": ["s1"]},
    {"id": "s3", "tool": "usual_rate", "args": {"region": "$s1.region"}, "needs": ["s1"]},
]


def test_dependencies_decide_the_order_and_results_flow():
    r = run_plan(PLAN, TOOLS, no_replan)
    assert r["status"] == "done" and r["error"] is None and r["replans"] == 0
    assert r["order"] == ["s1", "s2", "s3", "s4"]
    assert r["results"]["s4"] == {"text": "late share 0.31 against 0.09"}


def test_bad_plans_are_refused_before_any_tool_runs():
    CALLS.clear()
    first = {"id": "s1", "tool": "count_tickets", "args": {"week": "W51"}}
    bad = [
        [first, dict(first)],                                                           # duplicate id
        [first, {"id": "s2", "tool": "usual_rate", "args": {"region": "x"}, "needs": ["s9"]}],
        [first, {"id": "s2", "tool": "usual_rate", "args": {"region": "$s1.region"}}],      # uses s1 without needing it
        [first, {"id": "a", "tool": "usual_rate", "args": {"region": "x"}, "needs": ["b"]},
         {"id": "b", "tool": "usual_rate", "args": {"region": "x"}, "needs": ["a"]}],     # a cycle
    ]
    for plan in bad:
        with pytest.raises(ValueError):
            run_plan(plan, TOOLS, no_replan)
    assert CALLS == []


def test_failed_check_triggers_one_replan():
    seen = []

    def replan(failed_id, error, results):
        seen.append((failed_id, error, sorted(results)))
        return [{"id": "s2b", "tool": "usual_rate", "args": {"region": "$s1.region"}, "needs": ["s1"], "expect": ["late_share"]}]

    plan = [{"id": "s1", "tool": "count_tickets", "args": {"week": "W51"}},
            {"id": "s2", "tool": "count_tickets", "args": {"week": "W50"}, "needs": ["s1"], "expect": ["late_share"]}]
    r = run_plan(plan, TOOLS, replan)
    assert seen == [("s2", "s2: missing key late_share", ["s1"])]
    assert r["status"] == "done" and r["replans"] == 1 and r["order"] == ["s1", "s2b"]
    assert "s2" not in r["results"]


def test_errors_and_the_replan_limit():
    plan = [{"id": "s1", "tool": "delivery_stats", "args": {"region": "kano"}}]
    r = run_plan(plan, TOOLS, lambda *a: [{"id": "s1b", "tool": "delete_tickets", "args": {}}])
    assert r["status"] == "failed" and r["replans"] == 1
    assert r["error"] == "s1b: unknown tool delete_tickets"
    r0 = run_plan(plan, TOOLS, no_replan, max_replans=0)
    assert r0["status"] == "failed" and r0["error"] == "s1: TimeoutError: stats service did not answer"
    assert r0["results"] == {} and r0["order"] == []


def test_new_plan_is_checked_too():
    plan = [{"id": "s1", "tool": "count_tickets", "args": {"week": "W51"}},
            {"id": "s2", "tool": "delivery_stats", "args": {"region": "kano"}, "needs": ["s1"]}]
    with pytest.raises(ValueError):                   # reuses the id of a finished step
        run_plan(plan, TOOLS, lambda *a: [{"id": "s1", "tool": "usual_rate", "args": {"region": "x"}}])
    ok = run_plan(plan, TOOLS, lambda *a: [{"id": "s3", "tool": "usual_rate", "args": {"region": "$s1.region"}, "needs": ["s1"]}])
    assert ok["status"] == "done" and ok["order"] == ["s1", "s3"]


def test_empty_plan():
    assert run_plan([], TOOLS, no_replan) == {"status": "done", "results": {}, "order": [], "replans": 0, "error": None}
