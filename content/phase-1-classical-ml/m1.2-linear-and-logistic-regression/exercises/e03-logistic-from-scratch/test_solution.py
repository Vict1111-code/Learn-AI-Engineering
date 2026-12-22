import warnings
import numpy as np
from solution import sigmoid, log_loss, predict_proba, logistic_fit


def _data(seed=0, n=600):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 2))
    z = 2.0 * X[:, 0] - 1.0 * X[:, 1] + 0.5
    y = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(float)
    return X, y


def test_sigmoid_values_and_stability():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        s = sigmoid(np.array([-1000.0, 0.0, 1000.0]))
    assert s.tolist() == [0.0, 0.5, 1.0]


def test_log_loss_known_and_clipped():
    assert abs(log_loss([1, 0], [0.5, 0.5]) - np.log(2)) < 1e-12
    assert np.isfinite(log_loss([1], [0.0]))


def test_fit_beats_chance_and_lowers_loss():
    X, y = _data()
    w = logistic_fit(X, y)
    p = predict_proba(w, X)
    assert log_loss(y, p) < log_loss(y, np.full(len(y), 0.5)) - 0.1
    assert ((p >= 0.5) == y).mean() > 0.75


def test_recovers_direction_of_weights():
    X, y = _data(1, n=3000)
    w = logistic_fit(X, y)
    assert abs(w[1] - 2.0) < 0.35 and abs(w[2] + 1.0) < 0.3 and abs(w[0] - 0.5) < 0.25


def test_l2_shrinks_weights():
    X, y = _data()
    free = logistic_fit(X, y, l2=0.0)
    tight = logistic_fit(X, y, l2=1.0)
    assert np.linalg.norm(tight[1:]) < np.linalg.norm(free[1:])


def test_intercept_not_penalised():
    rng = np.random.default_rng(3)
    X = rng.normal(size=(4000, 2))                  # features carry no signal
    y = (rng.random(4000) < 0.9).astype(float)      # but 90% are positive
    w = logistic_fit(X, y, l2=1.0)
    assert abs(w[0] - np.log(0.9 / 0.1)) < 0.2
    assert np.all(np.abs(w[1:]) < 0.15)


def test_proba_shape():
    X, y = _data()
    assert predict_proba(logistic_fit(X, y, steps=10), X).shape == (len(y),)
