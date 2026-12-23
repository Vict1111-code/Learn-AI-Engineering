import math
import numpy as np
import pytest
from solution import roc_auc, roc_points


def test_perfect_and_reversed():
    assert roc_auc([0, 0, 1, 1], [0.1, 0.2, 0.8, 0.9]) == 1.0
    assert roc_auc([0, 0, 1, 1], [0.9, 0.8, 0.2, 0.1]) == 0.0


def test_known_value_by_pair_counting():
    y = [0, 1, 0, 1, 1, 0]
    s = [0.2, 0.7, 0.4, 0.4, 0.9, 0.1]
    pos = [s[i] for i in range(6) if y[i]]
    neg = [s[i] for i in range(6) if not y[i]]
    pairs = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg))
    assert roc_auc(y, s) == pytest.approx(pairs)


def test_ties_count_half():
    assert roc_auc([0, 1], [0.5, 0.5]) == 0.5
    assert roc_auc([0, 0, 1, 1], [0.3, 0.3, 0.3, 0.3]) == 0.5


def test_only_order_matters():
    rng = np.random.default_rng(0)
    y = rng.integers(0, 2, 200)
    s = rng.random(200)
    assert roc_auc(y, s) == pytest.approx(roc_auc(y, s ** 3))


def test_single_class_is_nan():
    assert math.isnan(roc_auc([1, 1, 1], [0.1, 0.2, 0.3]))


def test_roc_points_shape_and_area():
    y = [0, 0, 1, 1, 0, 1]
    s = [0.1, 0.4, 0.35, 0.8, 0.5, 0.9]
    pts = roc_points(y, s)
    assert pts[0] == (0.0, 0.0) and pts[-1] == (1.0, 1.0)
    assert len(pts) == len(set(s)) + 1
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    assert xs == sorted(xs) and ys == sorted(ys)
    area = sum((xs[i + 1] - xs[i]) * (ys[i + 1] + ys[i]) / 2 for i in range(len(pts) - 1))
    assert area == pytest.approx(roc_auc(y, s))
