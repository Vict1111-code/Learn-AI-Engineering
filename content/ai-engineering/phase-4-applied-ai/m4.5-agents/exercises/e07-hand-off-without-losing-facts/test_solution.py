from solution import run_handoffs

MSG = "My number 0803-555-0101 was charged twice for a data bundle, ticket T-88."


def recorder(*outs):
    outs, views = list(outs), []

    def agent(view):
        views.append(view)
        return outs.pop(0)
    agent.views = views
    return agent


def test_one_clean_handoff():
    front = recorder({"handoff": "billing", "summary": "0803-555-0101 charged twice, ticket T-88"})
    billing = recorder({"reply": "Refund started for 0803-555-0101."})
    r = run_handoffs(MSG, {"front": front, "billing": billing}, "front", keep=["0803-555-0101", "T-88"])
    assert r == {"status": "answered", "reply": "Refund started for 0803-555-0101.", "path": ["front", "billing"], "handoffs": 1}
    assert front.views[0] == {"message": MSG, "notes": [], "from": None, "error": None}
    assert billing.views[0] == {"message": MSG, "notes": ["0803-555-0101 charged twice, ticket T-88"], "from": "front", "error": None}


def test_summary_missing_a_fact_is_refused_and_retried():
    front = recorder({"handoff": "billing", "summary": "customer was charged twice"},
                     {"handoff": "billing", "summary": "charged twice, ticket T-88"},
                     {"handoff": "billing", "summary": "0803-555-0101 charged twice, T-88"})
    billing = recorder({"reply": "done"})
    r = run_handoffs(MSG, {"front": front, "billing": billing}, "front", keep=["0803-555-0101", "T-88"])
    assert r["status"] == "answered" and r["path"] == ["front", "front", "front", "billing"] and r["handoffs"] == 1
    assert front.views[1]["error"] == "handoff summary must mention: 0803-555-0101, T-88"
    assert front.views[2]["error"] == "handoff summary must mention: 0803-555-0101"
    assert billing.views[0]["error"] is None and billing.views[0]["notes"] == ["0803-555-0101 charged twice, T-88"]


def test_ping_pong_is_a_loop():
    billing = recorder({"handoff": "network", "summary": "not a billing issue"})
    network = recorder({"handoff": "billing", "summary": "looks like billing"})
    r = run_handoffs(MSG, {"billing": billing, "network": network}, "billing")
    assert r == {"status": "loop", "reply": None, "path": ["billing", "network"], "handoffs": 1}


def test_notes_grow_in_order():
    a = recorder({"handoff": "b", "summary": "from a"})
    b = recorder({"handoff": "c", "summary": "from b"})
    c = recorder({"reply": "ok"})
    r = run_handoffs("hi", {"a": a, "b": b, "c": c}, "a")
    assert r["handoffs"] == 2 and r["path"] == ["a", "b", "c"]
    assert c.views[0]["notes"] == ["from a", "from b"] and c.views[0]["from"] == "b"
    a.views[0]["notes"].append("changed")           # each call gets its own view
    assert b.views[0]["notes"] == ["from a"]


def test_unknown_agent_and_step_limit():
    front = recorder({"handoff": "refunds", "summary": "x"})
    assert run_handoffs("hi", {"front": front}, "front")["status"] == "unknown_agent"
    stubborn = recorder(*[{"handoff": "sim", "summary": "no facts"}] * 10)
    r = run_handoffs(MSG, {"front": stubborn, "sim": recorder()}, "front", keep=["T-88"], max_steps=3)
    assert r == {"status": "step_limit", "reply": None, "path": ["front"] * 3, "handoffs": 0}


def test_start_agent_answers_at_once():
    r = run_handoffs("hello", {"front": recorder({"reply": "Hi!"})}, "front", keep=["T-1"])
    assert r == {"status": "answered", "reply": "Hi!", "path": ["front"], "handoffs": 0}
