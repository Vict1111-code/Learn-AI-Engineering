import numpy as np
import pytest
from solution import count_outside, extrapolation_split, fit_range, outside_range

TRAIN = np.array([[120, 24.0], [400, 30.0], [0, 34.0], [250, 28.0]])


def test_fit_range():
    lo, hi = fit_range(TRAIN)
    assert lo.tolist() == [0.0, 24.0]
    assert hi.tolist() == [400.0, 34.0]


def test_outside_range_edges_are_inside():
    lo, hi = fit_range(TRAIN)
    new = np.array([[400, 24.0], [900, 29.0], [100, 35.5], [-1, 20.0], [200, 30.0]])
    assert outside_range(new, lo, hi).tolist() == [False, True, True, True, False]


def test_count_outside_per_column():
    lo, hi = fit_range(TRAIN)
    new = np.array([[900, 29.0], [100, 35.5], [-1, 20.0], [950, 36.0]])
    counts = count_outside(new, lo, hi)
    assert counts.tolist() == [3, 3]
    assert counts.dtype.kind == "i"


def test_extrapolation_split_puts_the_top_in_test():
    x = np.array([5, 40, 12, 33, 1, 18, 27, 9, 50, 22])
    train, test = extrapolation_split(x, 0.7)
    assert len(train) == 7 and len(test) == 3
    assert x[train].max() < x[test].min()
    assert sorted(x[test].tolist()) == [33, 40, 50]
    assert np.all(np.diff(train) > 0) and np.all(np.diff(test) > 0)


def test_extrapolation_split_ties_are_stable():
    x = np.array([3, 1, 3, 2, 3])
    train, test = extrapolation_split(x, 0.6)
    assert train.tolist() == [0, 1, 3]              # stable: the first 3 keeps its place
    assert test.tolist() == [2, 4]


def test_a_step_model_cannot_follow_the_trend():
    x = np.linspace(0, 10, 50)
    y = 2 * x
    train, test = extrapolation_split(x, 0.7)
    lo, hi = fit_range(x[train, None])
    assert outside_range(x[test, None], lo, hi).all()
    # the best a leaf can do beyond the edge is the largest training target
    assert y[test].min() > y[train].max()
