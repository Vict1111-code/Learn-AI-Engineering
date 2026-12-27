import pytest
from solution import rank


def test_orders_worst_first():
    runs = {"evasion": (50, 30), "injection": (20, 8), "backdoor": (10, 1)}
    out = rank(runs)
    assert [name for name, _ in out] == ["evasion", "injection", "backdoor"]
    assert out[0][1] == pytest.approx(0.6)


def test_ties_break_by_name():
    runs = {"beta": (10, 5), "alpha": (10, 5)}
    assert [name for name, _ in rank(runs)] == ["alpha", "beta"]
