import numpy as np
from solution import gini, entropy, best_split


def test_gini_known():
    assert gini([0, 0, 0, 0]) == 0.0
    assert abs(gini([0, 1]) - 0.5) < 1e-12
    assert abs(gini([0, 0, 0, 1]) - 0.375) < 1e-12
    assert gini([]) == 0.0


def test_entropy_known():
    assert entropy([1, 1, 1]) == 0.0
    assert abs(entropy([0, 1]) - 1.0) < 1e-12
    assert abs(entropy([0, 1, 2, 3]) - 2.0) < 1e-12
    assert entropy([]) == 0.0


def test_perfect_split():
    x = [1, 2, 3, 10, 11, 12]
    y = [0, 0, 0, 1, 1, 1]
    t, g = best_split(x, y)
    assert t == 6.5
    assert abs(g - 0.5) < 1e-12


def test_threshold_is_midpoint_of_distinct_values():
    t, _ = best_split([1, 1, 2, 2], [0, 0, 1, 1])
    assert t == 1.5


def test_constant_feature_has_no_split():
    assert best_split([5, 5, 5], [0, 1, 0]) == (None, 0.0)


def test_imperfect_split_gain():
    x = [1, 2, 3, 4]
    y = [0, 0, 1, 0]
    t, g = best_split(x, y)
    assert t in (2.5, 3.5)
    assert 0 < g < 0.375


def test_tie_prefers_smallest_threshold():
    x = [1, 2, 3, 4]
    y = [0, 1, 1, 0]          # splits at 1.5 and 3.5 are equally good
    t, _ = best_split(x, y)
    assert t == 1.5
