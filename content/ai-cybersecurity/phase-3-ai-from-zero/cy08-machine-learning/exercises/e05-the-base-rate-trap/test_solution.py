import pytest
from solution import expected


def test_rare_attacks_crush_precision():
    r = expected(n=1_000_000, prevalence=0.001, recall=0.99, fpr=0.01)
    assert r["tp"] == pytest.approx(990.0)
    assert r["fp"] == pytest.approx(9990.0)
    assert r["precision"] == pytest.approx(990 / (990 + 9990), rel=1e-6)   # about 0.09


def test_balanced_would_look_fine():
    r = expected(n=1000, prevalence=0.5, recall=0.99, fpr=0.01)
    assert r["precision"] > 0.98        # at 50/50 the same detector looks great


def test_no_alerts():
    r = expected(n=1000, prevalence=0.0, recall=0.99, fpr=0.0)
    assert r == {"tp": 0.0, "fp": 0.0, "precision": 0.0}
