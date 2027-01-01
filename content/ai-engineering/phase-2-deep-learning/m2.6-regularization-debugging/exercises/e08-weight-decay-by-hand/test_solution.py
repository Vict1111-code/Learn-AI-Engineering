import numpy as np
import pytest
from solution import l2_penalty, ridge_fit, sgd_step, shrink_after


def data(n=30, d=12, seed=5):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, d))
    w = np.zeros(d)
    w[:3] = [4.0, -2.0, 1.0]
    return X, 450 + X @ w + rng.normal(0, 3, n)


def test_l2_penalty():
    assert l2_penalty([np.array([3.0, 4.0]), np.array([[1.0]])], 0.1) == pytest.approx(0.05 * 26)
    assert l2_penalty([], 0.1) == 0.0


def test_the_step_includes_the_penalty_and_keeps_w():
    w = np.array([1.0, -2.0])
    new = sgd_step(w, np.array([0.5, 0.5]), lr=0.1, lam=0.2)
    assert np.allclose(new, [1.0 - 0.1 * (0.5 + 0.2), -2.0 - 0.1 * (0.5 - 0.4)])
    assert w.tolist() == [1.0, -2.0]


def test_decay_is_shrinking():
    w = np.array([2.0, -1.0])
    for _ in range(10):
        w = sgd_step(w, np.zeros(2), lr=0.1, lam=0.5)
    assert np.allclose(w, np.array([2.0, -1.0]) * shrink_after(0.1, 0.5, 10))
    assert shrink_after(0.1, 0.5, 10) == pytest.approx(0.95 ** 10)
    assert shrink_after(0.1, 0.0, 1000) == 1.0


def test_no_penalty_is_ordinary_least_squares():
    X, y = data()
    w, b = ridge_fit(X, y, 0.0)
    A = np.column_stack([X, np.ones(len(X))])
    want = np.linalg.lstsq(A, y, rcond=None)[0]
    assert np.allclose(w, want[:-1]) and b == pytest.approx(want[-1])


def test_more_penalty_gives_smaller_weights_and_more_training_error():
    X, y = data()
    sizes, errors = [], []
    for lam in (0.0, 1.0, 10.0, 100.0):
        w, b = ridge_fit(X, y, lam)
        sizes.append(np.linalg.norm(w))
        errors.append(np.mean((X @ w + b - y) ** 2))
    assert sizes == sorted(sizes, reverse=True) and errors == sorted(errors)


def test_the_bias_is_not_pulled_to_zero():
    X, y = data()
    w, b = ridge_fit(X, y, 1e9)
    assert np.abs(w).max() < 1e-5
    assert b == pytest.approx(y.mean(), rel=1e-6)


def test_a_moderate_penalty_helps_on_new_weeks():
    X, y = data(n=30)
    Xn, yn = data(n=500, seed=6)
    error = lambda lam: np.mean((Xn @ ridge_fit(X, y, lam)[0] + ridge_fit(X, y, lam)[1] - yn) ** 2)
    assert error(5.0) < error(0.0)
