import numpy as np
import pytest
from solution import permutation_importance, rank_features

rng = np.random.default_rng(0)
N = 400
TENURE = rng.uniform(0, 48, N)
TICKETS = rng.poisson(1.0, N).astype(float)
CODE = rng.integers(0, 1000, N).astype(float)
X = np.column_stack([TENURE, TICKETS, CODE])
Y = ((TENURE < 12) | (TICKETS >= 3)).astype(int)


def model(X):
    return ((X[:, 0] < 12) | (X[:, 1] >= 3)).astype(int)


def accuracy(y, p):
    return float(np.mean(y == p))


def test_unused_column_has_zero_importance():
    imp = permutation_importance(model, X, Y, accuracy, n_repeats=3, seed=1)
    assert imp.shape == (3,)
    assert imp[2] == 0.0
    assert imp[0] > imp[1] > 0


def test_useless_column_is_not_in_the_top_two():
    imp = permutation_importance(model, X, Y, accuracy, seed=2)
    assert rank_features(imp, ["tenure", "tickets", "random_code"]) == ["tenure", "tickets", "random_code"]


def test_reproducible_and_seed_matters():
    a = permutation_importance(model, X, Y, accuracy, seed=3)
    b = permutation_importance(model, X, Y, accuracy, seed=3)
    c = permutation_importance(model, X, Y, accuracy, seed=4)
    assert np.array_equal(a, b)
    assert not np.array_equal(a, c)


def test_one_generator_in_column_then_repeat_order():
    calls = []

    def recorder(Xs):
        calls.append(Xs.copy())
        return model(Xs)

    permutation_importance(recorder, X, Y, accuracy, n_repeats=2, seed=5)
    r = np.random.default_rng(5)
    want = [r.permutation(X[:, j]) for j in (0, 0, 1, 1, 2, 2)]
    assert len(calls) == 7                      # the base call, then 3 columns x 2 repeats
    for k, (j, w) in enumerate(zip((0, 0, 1, 1, 2, 2), want)):
        assert np.array_equal(calls[k + 1][:, j], w)


def test_input_is_not_changed():
    Xc = X.copy()
    permutation_importance(model, Xc, Y, accuracy, n_repeats=2)
    assert np.array_equal(Xc, X)


def test_rank_ties_keep_input_order():
    assert rank_features(np.array([0.1, 0.3, 0.1, 0.3]), ["a", "b", "c", "d"]) == ["b", "d", "a", "c"]
