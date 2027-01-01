import pytest
from solution import cost_by, span_cost, top_traces, trace_costs

PRICES = {   # US dollars per million tokens (invented)
    "small": {"input": 0.5, "cached_input": 0.05, "output": 2.0},
    "large": {"input": 3.0, "cached_input": 0.3, "output": 15.0},
}


def llm(trace, sid, parent, model, inp, out, cached=0):
    attrs = {"gen_ai.request.model": model, "gen_ai.usage.input_tokens": inp, "gen_ai.usage.output_tokens": out}
    if cached:
        attrs["cached_input_tokens"] = cached
    return {"trace_id": trace, "span_id": sid, "parent_id": parent, "kind": "llm", "attrs": attrs}


def root(trace, route):
    return {"trace_id": trace, "span_id": trace + "-r", "parent_id": None, "kind": "request", "attrs": {"route": route}}


SPANS = [
    root("t1", "delivery"), llm("t1", "a", "t1-r", "small", 2000, 300),
    root("t2", "refund"), llm("t2", "b", "t2-r", "large", 8000, 600, cached=6000),
    {"trace_id": "t2", "span_id": "c", "parent_id": "t2-r", "kind": "tool", "attrs": {"tool": "get_order"}},
    llm("t2", "d", "t2-r", "large", 9000, 400, cached=6000),
    root("t3", "refund"), llm("t3", "e", "t3-r", "large", 12000, 900),
    root("t4", "delivery"), llm("t4", "f", "t4-r", "small", 1500, 200),
]


def test_span_cost():
    assert span_cost(SPANS[1], PRICES) == pytest.approx(0.0016)
    assert span_cost(SPANS[3], PRICES) == pytest.approx(0.0168)
    assert span_cost(SPANS[4], PRICES) == 0.0


def test_span_cost_errors():
    with pytest.raises(ValueError):
        span_cost(llm("x", "y", None, "huge", 10, 10), PRICES)
    with pytest.raises(ValueError):
        span_cost(llm("x", "y", None, "small", 10, 10, cached=20), PRICES)


def test_trace_costs():
    assert trace_costs(SPANS, PRICES) == {"t1": 0.0016, "t2": 0.0336, "t3": 0.0495, "t4": 0.00115}


def test_cost_by_route():
    assert cost_by(SPANS, PRICES, "route") == {
        "delivery": {"requests": 2, "total": 0.00275, "per_request": 0.001375},
        "refund": {"requests": 2, "total": 0.0831, "per_request": 0.04155},
    }


def test_top_traces():
    assert top_traces(SPANS, PRICES, n=2) == [("t3", 0.0495), ("t2", 0.0336)]
    assert top_traces([], PRICES) == []
