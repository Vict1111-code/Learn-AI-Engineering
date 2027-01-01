from solution import simulate, stable_first

PRICES = {"input": 3.0, "cached_input": 0.3, "output": 15.0}
SYSTEM = ("You are Kora's support assistant. Rules: ...", 1200)
TOOLS = ("Tools: order_lookup, refund_status, ...", 800)


def now(t):
    return (f"Current time: {t}", 10)


def q(text):
    return (text, 30)


def test_a_shared_prefix_is_read_from_the_cache():
    reqs = [{"t": 0, "blocks": [SYSTEM, TOOLS, q("Where is my kettle?")], "output_tokens": 100},
            {"t": 20, "blocks": [SYSTEM, TOOLS, q("Can I return a fan?")], "output_tokens": 100}]
    out = simulate(reqs, PRICES)
    assert out["cached_tokens"] == [0, 2000]
    assert out["cost"] == round((2030 * 3 + 100 * 15 + 2000 * 0.3 + 30 * 3 + 100 * 15) / 1e6, 6)
    assert out["cached_share"] == round(2000 / 4060, 3)


def test_a_timestamp_at_the_top_breaks_every_hit():
    reqs = [{"t": t, "blocks": [now(t), SYSTEM, TOOLS, q(f"question {t}")], "output_tokens": 50}
            for t in (0, 10, 20, 30)]
    assert simulate(reqs, PRICES)["cached_tokens"] == [0, 0, 0, 0]
    fixed = [dict(r, blocks=stable_first(r["blocks"], lambda b: b[0].startswith(("Current time", "question"))))
             for r in reqs]
    assert fixed[0]["blocks"] == [SYSTEM, TOOLS, now(0), q("question 0")]
    out = simulate(fixed, PRICES)
    assert out["cached_tokens"] == [0, 2000, 2000, 2000]
    assert out["cost"] < simulate(reqs, PRICES)["cost"]


def test_the_longest_matching_prefix_counts():
    reqs = [{"t": 0, "blocks": [SYSTEM, TOOLS, q("a")], "output_tokens": 0},
            {"t": 1, "blocks": [SYSTEM, ("Tools: v2", 900), q("a")], "output_tokens": 0},
            {"t": 2, "blocks": [SYSTEM, TOOLS, q("a")], "output_tokens": 0}]
    assert simulate(reqs, PRICES)["cached_tokens"] == [0, 1200, 2030]


def test_entries_expire_unless_used():
    blocks = [SYSTEM, q("x")]
    reqs = [{"t": t, "blocks": blocks, "output_tokens": 0} for t in (0, 250, 500, 900)]
    # 250 and 500 are within 300 s of the last use; 900 is 400 s after 500
    assert simulate(reqs, PRICES)["cached_tokens"] == [0, 1230, 1230, 0]
    assert simulate(reqs, PRICES, ttl=400)["cached_tokens"] == [0, 1230, 1230, 1230]


def test_stable_first_keeps_the_order_inside_each_group():
    blocks = [("a", 1), ("B", 1), ("c", 1), ("D", 1)]
    assert stable_first(blocks, lambda b: b[0].isupper()) == [("a", 1), ("c", 1), ("B", 1), ("D", 1)]
    assert stable_first([], lambda b: True) == []


def test_nothing_to_send():
    assert simulate([], PRICES) == {"cached_tokens": [], "cost": 0.0, "cached_share": 0.0}
