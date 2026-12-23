import numpy as np
import pytest
from solution import ridge_fit


def _data(seed=0, n=80):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 3))
    y = 2.0 + X @ np.array([1.5, -2.0, 0.5]) + rng.normal(0, 0.1, n)
    return X, y


def test_alpha_zero_equals_ols():
    X, y = _data()
    A = np.c_[np.ones(len(X)), X]
    ols = np.linalg.lstsq(A, y, rcond=None)[0]
    assert np.allclose(ridge_fit(X, y, 0.0), ols, atol=1e-8)


def test_shrinks_with_alpha():
    X, y = _data()
    norms = [np.linalg.norm(ridge_fit(X, y, a)[1:]) for a in (0.0, 1.0, 10.0, 1000.0)]
    assert norms == sorted(norms, reverse=True)


def test_intercept_not_penalised():
    X, y = _data()
    w = ridge_fit(X, y + 500.0, 1e9)
    assert abs(w[0] - (y + 500.0).mean()) < 1e-3
    assert np.allclose(w[1:], 0, atol=1e-5)


def test_duplicate_columns_are_stable_and_shared():
    rng = np.random.default_rng(2)
    x = rng.normal(size=100)
    X = np.c_[x, x]                      # perfectly collinear
    y = 3 * x + 1
    w = ridge_fit(X, y, 1.0)
    assert abs(w[1] - w[2]) < 1e-9       # weight is shared equally
    assert abs(w[1] + w[2] - 3) < 0.1    # and the total effect is about right


def test_negative_alpha_rejected():
    X, y = _data()
    with pytest.raises(ValueError):
        ridge_fit(X, y, -0.1)
