from solution import children, critical_path, render, self_time, summary


def span(sid, parent, name, kind, start, end, **attrs):
    return {"span_id": sid, "parent_id": parent, "name": name, "kind": kind, "start_ms": start, "end_ms": end, "attrs": attrs}


SPANS = [
    span("s3", "s1", "llm.step1", "llm", 10120, 12300, input_tokens=1200, output_tokens=150, cost_usd=0.00195),
    span("s1", None, "request", "request", 0, 14000),
    span("s2", "s1", "tool.order_lookup", "tool", 40, 10040, tool="order_lookup", status="timeout"),
    span("s5", "s4", "llm.retry", "llm", 12350, 13800, input_tokens=1300, output_tokens=90, cost_usd=0.00175),
    span("s4", "s1", "agent.recover", "internal", 12300, 13900),
]


def test_children():
    assert children(SPANS) == {"s1": ["s2", "s3", "s4"], "s2": [], "s3": [], "s4": ["s5"], "s5": []}


def test_render():
    assert render(SPANS) == [
        "request 14000ms",
        "  tool.order_lookup 10000ms",
        "  llm.step1 2180ms",
        "  agent.recover 1600ms",
        "    llm.retry 1450ms",
    ]


def test_self_time():
    assert self_time(SPANS, "s1") == 14000 - 10000 - 2180 - 1600
    assert self_time(SPANS, "s4") == 150
    assert self_time(SPANS, "s2") == 10000


def test_critical_path():
    assert critical_path(SPANS) == ["request", "tool.order_lookup"]


def test_summary():
    assert summary(SPANS) == {"duration_ms": 14000, "llm_calls": 2, "tool_calls": 1, "tokens": 2740, "cost_usd": 0.0037}
