import numpy as np
from solution import ols_fit, predict_linear, r2_score


def test_recovers_exact_coefficients():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(50, 3))
    y = 4.0 + X @ np.array([2.0, -1.0, 0.5])
    w = ols_fit(X, y)
    assert np.allclose(w, [4.0, 2.0, -1.0, 0.5])


def test_predict_shape_and_values():
    w = np.array([1.0, 2.0])
    X = np.array([[1.0], [2.0], [3.0]])
    assert predict_linear(w, X).tolist() == [3.0, 5.0, 7.0]


def test_r2_perfect_and_mean_predictor():
    y = np.array([1.0, 2.0, 3.0, 4.0])
    assert r2_score(y, y) == 1.0
    assert abs(r2_score(y, np.full(4, y.mean()))) < 1e-12


def test_r2_can_be_negative():
    y = np.array([1.0, 2.0, 3.0])
    assert r2_score(y, np.array([10.0, 10.0, 10.0])) < 0


def test_constant_target():
    assert r2_score([5, 5, 5], [5, 5, 5]) == 1.0
    assert r2_score([5, 5, 5], [4, 5, 5]) == 0.0


def test_matches_noise_fit_quality():
    rng = np.random.default_rng(1)
    X = rng.normal(size=(500, 2))
    y = 1.0 + X @ np.array([3.0, -2.0]) + rng.normal(0, 0.1, 500)
    w = ols_fit(X, y)
    assert np.allclose(w, [1.0, 3.0, -2.0], atol=0.05)
    assert r2_score(y, predict_linear(w, X)) > 0.99
