import pytest
from solution import assemble, stream_report


def good():
    return [
        {"t": 0.42, "type": "text", "delta": ""},
        {"t": 0.61, "type": "text", "delta": "Your driver "},
        {"t": 0.70, "type": "usage", "input": 310, "output": 3},
        {"t": 0.83, "type": "text", "delta": "is 4 minutes away."},
        {"t": 0.90, "type": "usage", "input": 310, "output": 9},
        {"t": 0.91, "type": "stop", "reason": "end"},
    ]


def test_a_complete_stream():
    r = assemble(good())
    assert r == {"text": "Your driver is 4 minutes away.", "stop": "end", "input_tokens": 310, "output_tokens": 9,
                 "first_token_at": 0.61, "finished_at": 0.91, "complete": True}


def test_cut_by_the_length_limit_is_not_complete():
    ev = good()[:-1] + [{"t": 0.91, "type": "stop", "reason": "length"}]
    r = assemble(ev)
    assert r["stop"] == "length" and r["complete"] is False and r["text"].endswith("away.")


def test_interrupted_and_error():
    r = assemble(good()[:3])
    assert r["stop"] == "interrupted" and r["finished_at"] == 0.70 and r["complete"] is False
    assert r["text"] == "Your driver " and r["output_tokens"] == 3
    ev = good()[:2] + [{"t": 1.5, "type": "error", "message": "connection reset"},
                       {"t": 1.6, "type": "text", "delta": "ghost"}]
    r = assemble(ev)
    assert r["stop"] == "error" and r["text"] == "Your driver " and r["finished_at"] == 1.5


def test_no_events_and_no_usage():
    assert assemble([]) == {"text": "", "stop": "interrupted", "input_tokens": None, "output_tokens": None,
                            "first_token_at": None, "finished_at": 0.0, "complete": False}
    r = assemble([{"t": 0.2, "type": "stop", "reason": "refusal"}])
    assert r["stop"] == "refusal" and r["input_tokens"] is None and r["first_token_at"] is None


def test_events_after_stop_are_ignored():
    r = assemble(good() + [{"t": 2.0, "type": "text", "delta": " Extra."}])
    assert r["text"] == "Your driver is 4 minutes away." and r["finished_at"] == 0.91


def test_broken_order_raises():
    ev = good()
    ev[3]["t"] = 0.5
    with pytest.raises(ValueError):
        assemble(ev)


def test_report():
    cut = good()[:-1] + [{"t": 0.91, "type": "stop", "reason": "length"}]
    slow = [{"t": 2.4, "type": "text", "delta": "Hi"}, {"t": 2.5, "type": "stop", "reason": "end"}]
    results = [assemble(good()), assemble(cut), assemble(slow), assemble([])]
    rep = stream_report(results)
    assert rep == {"calls": 4, "complete_share": 0.5, "cut_by_length": 1, "median_first_token": 0.61}
    assert stream_report([]) == {"calls": 0, "complete_share": 0.0, "cut_by_length": 0, "median_first_token": None}
