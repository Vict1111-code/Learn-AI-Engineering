import math

import pytest
from solution import bootstrap_interval, interval, questions_needed, standard_error, tied_with_leader


def test_standard_error():
    assert standard_error(0.7, 500) == pytest.approx(math.sqrt(0.21 / 500))
    assert standard_error(0.0, 10) == 0.0
    for p, n in [(0.5, 0), (1.2, 10)]:
        with pytest.raises(ValueError):
            standard_error(p, n)


def test_interval():
    low, high = interval(0.713, 500)
    assert (low, high) == pytest.approx((0.713 - 1.96 * standard_error(0.713, 500), 0.713 + 1.96 * standard_error(0.713, 500)))
    assert high - low == pytest.approx(0.0793, abs=1e-4), "about plus or minus 4 points on 500 questions"
    assert interval(0.99, 20)[1] == 1.0 and interval(0.01, 20)[0] == 0.0


def test_bootstrap_agrees_with_the_formula():
    results = [1] * 357 + [0] * 143                     # 71.4 % of 500
    low, high = bootstrap_interval(results)
    f_low, f_high = interval(0.714, 500)
    assert low == pytest.approx(f_low, abs=0.01) and high == pytest.approx(f_high, abs=0.01)
    assert bootstrap_interval(results) == bootstrap_interval(results), "the seed makes it repeatable"


def test_the_leaderboard_is_a_tie():
    scores = {"new model": 0.713, "model B": 0.701, "model C": 0.698, "model D": 0.612}
    assert tied_with_leader(scores, 500) == ["model B", "model C"]
    assert tied_with_leader(scores, 50_000) == []


def test_a_shared_first_place():
    assert tied_with_leader({"b": 0.8, "a": 0.8, "c": 0.5}, 100) == ["b"]


def test_questions_needed():
    n = questions_needed(0.7, 0.01)
    assert 1.96 * standard_error(0.7, n) <= 0.01 < 1.96 * standard_error(0.7, n - 1)
    assert n == 8068
    assert questions_needed(0.5, 0.05) == 385
