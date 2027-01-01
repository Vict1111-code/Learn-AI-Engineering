import numpy as np
import pytest
from solution import evaluate_rule, fit_rule, rule_predict


def test_rule_predict_is_strictly_greater():
    assert rule_predict([0, 3, 4, 7], 3).tolist() == [0, 0, 1, 1]


def test_evaluate_rule_by_hand():
    x = [0, 1, 5, 6, 2, 8]
    y = [0, 0, 1, 0, 1, 1]
    m = evaluate_rule(x, y, 4)                     # flags 5, 6, 8
    assert m["precision"] == pytest.approx(2 / 3)
    assert m["recall"] == pytest.approx(2 / 3)
    assert m["f1"] == pytest.approx(2 / 3)
    assert m["accuracy"] == pytest.approx(4 / 6)
    assert all(isinstance(v, float) for v in m.values())


def test_evaluate_rule_edge_cases():
    m = evaluate_rule([1, 2], [1, 0], 10)          # flags nobody
    assert m == {"accuracy": 0.5, "precision": 0.0, "recall": 0.0, "f1": 0.0}
    m = evaluate_rule([1, 2], [0, 0], 0)           # no churners at all
    assert m["recall"] == 0.0 and m["f1"] == 0.0


def test_fit_rule_finds_the_clean_cut():
    x = np.array([0, 1, 1, 2, 3, 4, 5, 6])
    y = np.array([0, 0, 0, 0, 1, 1, 1, 1])
    assert fit_rule(x, y) == 2.0
    assert isinstance(fit_rule(x, y), float)


def test_fit_rule_ties_go_to_the_smallest_threshold():
    x = np.array([1, 2, 3, 4, 5])
    y = np.array([0, 1, 0, 0, 1])
    # t=1 flags 2..5 (f1 2/3); t=4 flags only 5 (f1 2/3 too); the others are lower
    assert fit_rule(x, y) == 1.0


def test_fit_rule_with_no_churners_flags_nobody():
    x = np.array([3, 1, 2])
    assert fit_rule(x, np.zeros(3, dtype=int)) == 3.0


def test_fit_on_train_then_judge_on_validation():
    rng = np.random.default_rng(5)
    calls = rng.poisson(1.5, 600)
    churn = (rng.random(600) < np.where(calls > 3, 0.7, 0.05)).astype(int)
    t = fit_rule(calls[:400], churn[:400])
    assert t == 3.0
    val = evaluate_rule(calls[400:], churn[400:], t)
    assert val["precision"] > 0.5 and val["accuracy"] > 0.9
