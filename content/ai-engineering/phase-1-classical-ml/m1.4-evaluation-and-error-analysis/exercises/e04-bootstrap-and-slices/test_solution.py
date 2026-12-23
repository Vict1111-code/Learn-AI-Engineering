import numpy as np
import pytest
from solution import bootstrap_ci, slice_report, worst_slice


def acc(a, b):
    return float(np.mean(np.asarray(a) == np.asarray(b)))


def test_ci_is_reproducible_and_ordered():
    rng = np.random.default_rng(0)
    y = rng.integers(0, 2, 200)
    p = np.where(rng.random(200) < 0.85, y, 1 - y)
    a = bootstrap_ci(y, p, acc, n_boot=300, seed=4)
    b = bootstrap_ci(y, p, acc, n_boot=300, seed=4)
    assert a == b and a[0] < a[1]


def test_ci_contains_point_estimate_and_width_shrinks_with_n():
    rng = np.random.default_rng(1)
    def make(n):
        y = rng.integers(0, 2, n)
        return y, np.where(rng.random(n) < 0.8, y, 1 - y)
    ys, ps = make(100)
    yl, pl = make(4000)
    cs = bootstrap_ci(ys, ps, acc, n_boot=400)
    cl = bootstrap_ci(yl, pl, acc, n_boot=400)
    assert cs[0] <= acc(ys, ps) <= cs[1]
    assert (cl[1] - cl[0]) < (cs[1] - cs[0]) / 3


def test_ci_of_constant_metric_is_a_point():
    lo, hi = bootstrap_ci([1, 0, 1, 0], [1, 0, 1, 0], acc, n_boot=50)
    assert lo == hi == 1.0


def test_slice_report_counts_and_order():
    y = [1, 1, 0, 0, 1, 0]
    p = [1, 0, 0, 0, 0, 1]
    g = ["b", "b", "a", "a", "c", "c"]
    r = slice_report(y, p, g)
    assert list(r) == ["a", "b", "c"]
    assert r["a"] == {"n": 2, "accuracy": 1.0}
    assert r["b"] == {"n": 2, "accuracy": 0.5}
    assert r["c"] == {"n": 2, "accuracy": 0.0}


def test_worst_slice_respects_min_n_and_ties():
    rep = {"a": {"n": 3, "accuracy": 0.0}, "b": {"n": 50, "accuracy": 0.6},
           "c": {"n": 60, "accuracy": 0.6}, "d": {"n": 80, "accuracy": 0.9}}
    assert worst_slice(rep) == "a"
    assert worst_slice(rep, min_n=10) == "b"      # tie b/c -> sorts first
    assert worst_slice(rep, min_n=1000) is None
