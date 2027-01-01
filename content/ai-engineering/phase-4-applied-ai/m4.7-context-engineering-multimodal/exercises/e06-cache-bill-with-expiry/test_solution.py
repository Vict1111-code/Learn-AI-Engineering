import pytest
from solution import baseline, bill, cheapest


def call(t, tail=500, prefix="policy-v3", tokens=6000):
    return {"t": t, "prefix": prefix, "prefix_tokens": tokens, "tail_tokens": tail}


BURSTS = [call(0), call(60), call(120), call(1500), call(1560), call(1620)]
OPTIONS = {"5 minutes": (300, 1.25), "1 hour": (3600, 2.0)}


def test_a_burst_writes_once_then_reads():
    r = bill(BURSTS[:3])
    assert r["calls"] == [{"hit": False, "cost": 8000.0}, {"hit": True, "cost": 1100.0}, {"hit": True, "cost": 1100.0}]
    assert r["total"] == 10200.0 and r["hit_rate"] == pytest.approx(0.667)


def test_expiry_counts_from_the_last_use():
    calls = [call(0), call(250), call(500), call(801)]       # 250 and 500 are within 300 of the last use; 801 is not
    r = bill(calls)
    assert [c["hit"] for c in r["calls"]] == [False, True, True, False]
    assert bill([call(0), call(300)])["calls"][1]["hit"] is True           # exactly at the limit still hits


def test_two_bursts_with_a_gap():
    r = bill(BURSTS)
    assert [c["hit"] for c in r["calls"]] == [False, True, True, False, True, True]
    assert r["total"] == 20400.0 and r["hit_rate"] == pytest.approx(0.667)
    assert baseline(BURSTS) == 39000.0


def test_prefixes_are_separate_and_short_ones_are_not_cached():
    calls = [call(0), call(10, prefix="policy-v4"), call(20), call(30, tokens=800, prefix="tiny"), call(40, tokens=800, prefix="tiny")]
    r = bill(calls)
    assert [c["hit"] for c in r["calls"]] == [False, False, True, False, False]
    assert r["calls"][3]["cost"] == 1300.0 and r["calls"][4]["cost"] == 1300.0


def test_rare_calls_cost_more_than_no_cache():
    rare = [call(t) for t in range(0, 3600, 600)]                # every ten minutes
    five = bill(rare)
    assert five["hit_rate"] == 0.0 and five["total"] > baseline(rare)
    assert five["total"] == 48000.0 and baseline(rare) == 39000.0


def test_cheapest_option():
    rare = [call(t) for t in range(0, 3600, 600)]
    assert cheapest(rare, OPTIONS) == ("1 hour", 18000.0)       # one write at 2.0, then five reads
    assert cheapest(BURSTS, OPTIONS) == ("1 hour", 18000.0)      # the 23-minute gap fits in an hour
    far_apart = [call(0), call(60), call(120), call(5000), call(5060), call(5120)]
    assert cheapest(far_apart, OPTIONS) == ("5 minutes", 20400.0)  # both options write twice; 1.25 beats 2.0
    assert cheapest([call(0)], {"a": (300, 1.25), "b": (600, 1.25)}) == ("a", 8000.0)


def test_empty_day():
    assert bill([]) == {"calls": [], "total": 0.0, "hit_rate": 0.0}
    assert baseline([]) == 0.0
