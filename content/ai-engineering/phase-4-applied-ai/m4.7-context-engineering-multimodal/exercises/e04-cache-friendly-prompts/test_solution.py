import pytest
from solution import cache_report, common_prefix, first_breaks, move_volatile_last


def b(text, tokens):
    return {"text": text, "tokens": tokens}


SYSTEM, CONTRACT = b("You answer questions about the contract.", 400), b("<contract>...60 pages...</contract>", 20000)


def bad(i, q):
    return [b(f"Current time: 14:0{i}", 10), SYSTEM, CONTRACT, b(q, 50)]


def good(i, q):
    return [SYSTEM, CONTRACT, b(f"Current time: 14:0{i}", 10), b(q, 50)]


QS = ["What is the notice period?", "Who pays for repairs?", "Can I sublet?"]


def test_common_prefix():
    assert common_prefix(good(1, "a"), good(2, "b")) == 2
    assert common_prefix(bad(1, "a"), bad(2, "b")) == 0
    assert common_prefix([SYSTEM], [SYSTEM, CONTRACT]) == 1
    assert common_prefix([], [SYSTEM]) == 0


def test_bad_order_never_hits():
    r = cache_report([bad(i, q) for i, q in enumerate(QS)])
    assert [c["cached"] for c in r["calls"]] == [0, 0, 0]
    assert r["calls"][0] == {"total": 20460, "cached": 0, "cost": 25575.0}
    assert r["total_cost"] == 76725.0 and r["uncached_cost"] == 61380


def test_good_order_hits():
    r = cache_report([good(i, q) for i, q in enumerate(QS)])
    assert [c["cached"] for c in r["calls"]] == [0, 20400, 20400]
    assert r["calls"][1] == {"total": 20460, "cached": 20400, "cost": 2115.0}
    assert r["total_cost"] == round(25575 + 2 * 2115, 2)


def test_short_prompts_are_not_cached():
    tiny = [[b("hi", 100), b("q1", 10)], [b("hi", 100), b("q2", 10)]]
    r = cache_report(tiny)
    assert r["calls"] == [{"total": 110, "cached": 0, "cost": 110.0}, {"total": 110, "cached": 0, "cost": 110.0}]


def test_short_shared_prefix_is_not_a_hit():
    p = [[b("sys", 300), b("doc A", 600)], [b("sys", 300), b("doc B", 600)]]
    r = cache_report(p, min_tokens=512)
    assert r["calls"][1] == {"total": 900, "cached": 0, "cost": 1125.0}


def test_custom_prices():
    r = cache_report([good(1, "a"), good(2, "b")], read=0.05, write=1.25)
    assert r["calls"][1]["cost"] == round(20400 * 0.05 + 60 * 1.25, 2)


def test_first_breaks():
    assert first_breaks([bad(1, "a"), bad(2, "b")]) == ["Current time: 14:02"]
    assert first_breaks([good(1, "a"), good(2, "b"), good(2, "c")]) == ["Current time: 14:02", "c"]
    assert first_breaks([[SYSTEM], [SYSTEM, CONTRACT]]) == [None]


def test_move_volatile_last():
    p = bad(3, "Can I sublet?")
    fixed = move_volatile_last(p, lambda blk: blk["text"].startswith("Current time"))
    assert [x["text"] for x in fixed] == [SYSTEM["text"], CONTRACT["text"], "Can I sublet?", "Current time: 14:03"]
    assert p[0]["text"].startswith("Current time")
