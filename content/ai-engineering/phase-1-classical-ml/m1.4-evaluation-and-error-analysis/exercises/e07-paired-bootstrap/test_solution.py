import numpy as np
import pytest
from solution import disagreements, paired_bootstrap_diff, verdict


def acc(y, p):
    return float(np.mean(y == p))


def models(seed, n=500, keep=0.85):
    rng = np.random.default_rng(seed)
    y = rng.integers(0, 2, n)
    a = np.where(rng.random(n) < 0.76, y, 1 - y)
    b = np.where(rng.random(n) < keep, a, y)          # B fixes some of A's mistakes
    return y, a, b


def test_disagreements_by_hand():
    y = [1, 0, 1, 1, 0]
    a = [1, 1, 0, 1, 0]
    b = [0, 0, 1, 1, 1]
    assert disagreements(y, a, b) == (2, 2)
    assert all(isinstance(v, int) for v in disagreements(y, a, b))


def test_the_point_difference_and_ordering():
    y, a, b = models(0)
    d, lo, hi = paired_bootstrap_diff(y, a, b, acc, n_boot=500)
    assert d == pytest.approx(acc(y, b) - acc(y, a))
    assert lo <= d <= hi
    assert all(isinstance(v, float) for v in (d, lo, hi))


def test_uses_the_same_rows_for_both_models():
    y, a, _ = models(1)
    d, lo, hi = paired_bootstrap_diff(y, a, a.copy(), acc, n_boot=200)
    assert (d, lo, hi) == (0.0, 0.0, 0.0)             # identical models: no difference in any resample


def test_pairing_finds_a_small_real_gain():
    y, a, b = models(12)
    only_a, only_b = disagreements(y, a, b)
    assert only_a == 0 and only_b > 0                  # B never breaks what A got right
    d, lo, hi = paired_bootstrap_diff(y, a, b, acc, n_boot=1000, seed=0)
    assert lo > 0
    assert verdict(lo, hi) == "B is better"


def test_reproducible_with_a_seed():
    y, a, b = models(3, keep=0.5)
    assert paired_bootstrap_diff(y, a, b, acc, n_boot=300, seed=9) == paired_bootstrap_diff(y, a, b, acc, n_boot=300, seed=9)


def test_verdict():
    assert verdict(0.01, 0.05) == "B is better"
    assert verdict(-0.05, -0.001) == "A is better"
    assert verdict(-0.01, 0.03) == "no clear winner"
    assert verdict(0.0, 0.02) == "no clear winner"
