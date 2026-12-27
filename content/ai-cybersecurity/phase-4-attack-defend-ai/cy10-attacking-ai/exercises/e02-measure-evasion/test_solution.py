import numpy as np
import pytest
from solution import attack_success_rate

W = np.array([2.0, -1.0])
X = np.array([[1.0, 0.0], [0.4, 0.0], [2.0, 0.0], [0.3, 0.0]])   # scores 2,0.8,4,0.6 -> flip 1.0,0.4,2.0,0.3


def test_budget_one():
    assert attack_success_rate(W, 0.0, X, 1.0) == pytest.approx(0.75)


def test_budget_small():
    assert attack_success_rate(W, 0.0, X, 0.5) == pytest.approx(0.5)


def test_budget_large():
    assert attack_success_rate(W, 0.0, X, 2.0) == pytest.approx(1.0)


def test_division_by_strongest_matters():
    # with raw-gap (no division) the rate at budget 1.0 would be wrong (only 0.6<=1 -> 0.25)
    assert attack_success_rate(W, 0.0, X, 1.0) != pytest.approx(0.25)
