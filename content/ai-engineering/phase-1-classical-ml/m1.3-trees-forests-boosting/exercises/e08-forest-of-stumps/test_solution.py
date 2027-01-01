import numpy as np
import pytest
from solution import best_stump, fit_forest, per_class_recall, predict_forest


def land(seed, n):
    """Synthetic plots: elevation (m), slope (deg), distance to water (m); 3 cover classes."""
    rng = np.random.default_rng(seed)
    elev = rng.uniform(1200, 1900, n)
    slope = rng.uniform(0, 30, n)
    water = rng.uniform(0, 800, n)
    y = np.where(elev > 1650, 2, np.where(water < 300, 1, 0))
    return np.column_stack([elev, slope, water]), y


def test_best_stump_by_hand():
    X = np.array([[1, 5], [2, 5], [3, 1], [4, 1], [5, 9], [6, 9]], dtype=float)
    y = np.array([0, 0, 1, 1, 2, 2])
    f, t, left, right = best_stump(X, y, [0, 1])
    assert (f, t, left, right) == (0, 2.5, 0, 1)    # ties: feature 0, smallest threshold, smallest label
    f, t, left, right = best_stump(X, y, [1])
    assert (f, t) == (1, 3.0) and left == 1 and right == 0


def test_stump_with_nothing_to_split():
    X = np.ones((4, 2))
    assert best_stump(X, np.array([2, 1, 1, 2]), [0, 1]) == (None, None, 1, 1)


def test_forest_is_reproducible_and_uses_few_features():
    X, y = land(0, 300)
    a = fit_forest(X, y, n_trees=15, max_features=2, seed=7)
    b = fit_forest(X, y, n_trees=15, max_features=2, seed=7)
    assert a == b and len(a) == 15
    assert {s[0] for s in a} <= {0, 1, 2}


def test_forest_follows_the_documented_random_order():
    X, y = land(1, 120)
    forest = fit_forest(X, y, n_trees=3, max_features=1, seed=3)
    rng = np.random.default_rng(3)
    for stump in forest:
        rows = rng.integers(0, 120, size=120)
        feats = sorted(rng.choice(3, size=1, replace=False).tolist())
        assert stump == best_stump(X[rows], y[rows], feats)


def test_forest_predicts_new_plots_well():
    X, y = land(2, 600)
    Xt, yt = land(3, 400)
    forest = fit_forest(X, y, n_trees=40, max_features=2, seed=0)
    pred = predict_forest(forest, Xt, 3)
    assert pred.shape == (400,)
    assert np.mean(pred == yt) > 0.75


def test_vote_ties_go_to_the_smallest_label():
    forest = [(None, None, 2, 2), (None, None, 1, 1), (0, 0.5, 0, 2)]
    X = np.array([[0.0], [1.0]])
    assert predict_forest(forest, X, 3).tolist() == [0, 2]


def test_per_class_recall():
    y = np.array([0, 0, 1, 1, 1, 2])
    pred = np.array([0, 1, 1, 1, 0, 0])
    assert per_class_recall(y, pred, 4) == [0.5, pytest.approx(2 / 3), 0.0, None]
