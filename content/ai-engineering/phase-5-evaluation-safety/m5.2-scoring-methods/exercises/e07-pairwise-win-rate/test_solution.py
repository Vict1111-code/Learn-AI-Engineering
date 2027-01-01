import pytest
from solution import bootstrap_interval, counts, decide, win_rate

CLEAR = ["B"] * 38 + ["A"] * 14 + ["tie"] * 8
CLOSE = ["B"] * 26 + ["A"] * 24 + ["tie"] * 10


def test_counts():
    assert counts(CLEAR) == {"A": 14, "B": 38, "tie": 8}
    with pytest.raises(ValueError):
        counts(["B", "draw"])


def test_win_rate_counts_ties_half():
    assert win_rate(CLEAR) == 0.7
    assert win_rate(["tie", "tie"]) == 0.5
    assert win_rate(["A", "B", "B", "tie"]) == 0.625
    with pytest.raises(ValueError):
        win_rate([])


def test_bootstrap_interval_is_repeatable_and_contains_the_rate():
    low, high = bootstrap_interval(CLEAR, rounds=500, seed=1)
    assert (low, high) == bootstrap_interval(CLEAR, rounds=500, seed=1)
    assert low < win_rate(CLEAR) < high
    assert 0.55 < low and high < 0.85


def test_bootstrap_of_all_ties():
    assert bootstrap_interval(["tie"] * 10, rounds=200) == (0.5, 0.5)


def test_decide():
    assert decide(CLEAR, rounds=500, seed=1) == "B better"
    assert decide(CLOSE, rounds=500, seed=1) == "no clear winner"
    flipped = [{"A": "B", "B": "A", "tie": "tie"}[v] for v in CLEAR]
    assert decide(flipped, rounds=500, seed=1) == "A better"
