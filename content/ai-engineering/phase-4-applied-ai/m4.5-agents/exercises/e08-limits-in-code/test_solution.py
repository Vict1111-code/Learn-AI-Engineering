from solution import RunGuard


def test_allowed_calls_are_counted():
    g = RunGuard(max_steps=5, max_cost=1.0)
    assert g.check("search_tickets", {"week": "W51"}, 0.1) is None
    assert g.check("count_tickets", {"week": "W51", "by": "category"}, 0.2) is None
    assert g.report() == {"steps": 2, "spent": 0.3, "calls": {"search_tickets": 1, "count_tickets": 1}, "stopped": None}


def test_step_limit_and_it_sticks():
    g = RunGuard(max_steps=2, max_cost=10)
    assert g.check("a", {}, 0) is None and g.check("b", {}, 0) is None
    assert g.check("c", {}, 0) == "step_limit"
    assert g.check("forbidden_one", {}, 0) == "step_limit"           # the first reason stays
    assert g.report()["steps"] == 2 and g.report()["stopped"] == "step_limit"


def test_cost_is_checked_before_the_call():
    g = RunGuard(max_steps=10, max_cost=0.3)
    assert g.check("a", {"n": 1}, 0.1) is None
    assert g.check("a", {"n": 2}, 0.2) is None                       # exactly at the ceiling is allowed
    assert g.check("a", {"n": 3}, 0.01) == "cost_limit"
    assert g.report()["spent"] == 0.3


def test_forbidden_tool_stops_the_run():
    g = RunGuard(max_steps=10, max_cost=1, forbidden=["send_report"])
    assert g.check("send_report", {"to": "boss"}, 0) == "forbidden: send_report"
    assert g.check("search_tickets", {}, 0) == "forbidden: send_report"
    assert g.report()["steps"] == 0


def test_per_tool_limit():
    g = RunGuard(max_steps=10, max_cost=1, max_calls_per_tool={"delivery_stats": 2})
    for region in ["lagos", "abuja"]:
        assert g.check("delivery_stats", {"region": region}, 0) is None
    assert g.check("delivery_stats", {"region": "kano"}, 0) == "tool_limit: delivery_stats"


def test_identical_calls_in_a_row():
    g = RunGuard(max_steps=10, max_cost=1)
    assert g.check("search_tickets", {"week": "W51", "limit": 20}, 0) is None
    assert g.check("search_tickets", {"limit": 20, "week": "W51"}, 0) is None     # same arguments, other order
    assert g.check("search_tickets", {"week": "W51", "limit": 20}, 0) == "repeating: search_tickets"


def test_different_calls_break_the_repeat():
    g = RunGuard(max_steps=10, max_cost=1, repeat_limit=2)
    assert g.check("a", {"x": 1}, 0) is None
    assert g.check("b", {"x": 1}, 0) is None
    assert g.check("a", {"x": 1}, 0) is None                          # not in a row
    assert g.check("a", {"x": 2}, 0) is None                          # other arguments
    assert g.check("a", {"x": 2}, 0) == "repeating: a"
    assert g.report()["calls"] == {"a": 3, "b": 1}
