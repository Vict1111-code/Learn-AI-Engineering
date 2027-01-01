import math

import pytest
from solution import new_probability, odds, odds_ratio_table, prob_from_log_odds


def test_odds_values_and_limits():
    assert odds(0.2) == pytest.approx(0.25)
    assert odds(0.0) == 0.0
    with pytest.raises(ValueError):
        odds(1.0)
    with pytest.raises(ValueError):
        odds(-0.1)


def test_prob_from_log_odds_round_trip_and_extremes():
    for p in (0.01, 0.3, 0.5, 0.97):
        assert prob_from_log_odds(math.log(odds(p))) == pytest.approx(p)
    assert prob_from_log_odds(1000) == pytest.approx(1.0)
    assert prob_from_log_odds(-1000) == pytest.approx(0.0)
    assert isinstance(prob_from_log_odds(0.3), float)


def test_odds_ratio_table_values_and_order():
    names = ["income", "late_payments", "tenure_months"]
    w = [-1.5, -0.00001, 0.7, -0.01]
    steps = [50_000, 1, 12]
    table = odds_ratio_table(names, w, steps)
    assert [r[0] for r in table] == ["late_payments", "income", "tenure_months"]
    d = dict(table)
    assert d["late_payments"] == pytest.approx(math.exp(0.7))
    assert d["income"] == pytest.approx(math.exp(-0.5))
    assert d["tenure_months"] == pytest.approx(math.exp(-0.12))
    assert all(isinstance(v, float) for _, v in table)


def test_table_ties_keep_input_order():
    table = odds_ratio_table(["b", "a", "c"], [0.0, 0.25, 0.5, 0.1], [2, 1, 1])
    assert [r[0] for r in table] == ["b", "a", "c"]   # b and a both give exp(0.5)


def test_doubling_the_odds_is_not_doubling_the_risk():
    coef = math.log(2)
    assert new_probability(0.10, coef, 1) == pytest.approx(0.2 / 1.1)
    assert new_probability(0.60, coef, 1) == pytest.approx(0.75)
    assert new_probability(0.10, coef, 0) == pytest.approx(0.10)


def test_negative_change_lowers_the_probability():
    assert new_probability(0.3, 0.7, -2) < 0.3
    assert new_probability(0.3, -0.7, -2) > 0.3
