import numpy as np
import pytest
from solution import loss_and_grads, max_relative_error, numeric_grads, train


def params(d=2, h=5, seed=0):
    r = np.random.default_rng(seed)
    return {"W1": r.normal(0, 1, (d, h)), "b1": r.normal(0, 0.1, h), "W2": r.normal(0, 1, (h, 1)), "b2": np.zeros(1)}


rng = np.random.default_rng(1)
X = rng.normal(size=(40, 2))
Y = (X[:, 0] * X[:, 1] > 0).astype(float)      # XOR-like: no straight line separates it


def test_loss_at_zero_weights_is_log_2():
    p = {k: np.zeros_like(v) for k, v in params().items()}
    assert loss_and_grads(p, X, Y)[0] == pytest.approx(np.log(2))


def test_gradient_shapes_match_the_parameters():
    p = params(d=2, h=7)
    _, g = loss_and_grads(p, X, Y)
    assert {k: v.shape for k, v in g.items()} == {k: v.shape for k, v in p.items()}


def test_numeric_gradient_of_a_known_function():
    p = {"a": np.array([1.0, -2.0]), "b": np.array([[3.0]])}
    g = numeric_grads(lambda q: float((q["a"] ** 2).sum() + 5 * q["b"][0, 0]), p)
    assert g["a"] == pytest.approx([2, -4]) and g["b"] == pytest.approx(np.array([[5]]))


def test_numeric_gradient_restores_the_parameters():
    p = params()
    before = {k: v.copy() for k, v in p.items()}
    numeric_grads(lambda q: loss_and_grads(q, X, Y)[0], p)
    assert all(np.array_equal(p[k], before[k]) for k in p)


def test_max_relative_error():
    a, b = {"x": np.array([1.0, 0.0])}, {"x": np.array([3.0, 0.0])}
    assert max_relative_error(a, a) == 0
    assert max_relative_error(a, b) == pytest.approx(0.5)


@pytest.mark.parametrize("seed", range(3))
def test_your_gradient_matches_the_numeric_one(seed):
    p = params(seed=seed)
    _, g = loss_and_grads(p, X, Y)
    assert max_relative_error(g, numeric_grads(lambda q: loss_and_grads(q, X, Y)[0], p)) < 1e-5


def test_training_solves_what_a_line_cannot():
    p0 = params(h=8)
    before = {k: v.copy() for k, v in p0.items()}
    p, losses = train(p0, X, Y, lr=1.0, steps=1500)
    assert len(losses) == 1500 and losses[0] == pytest.approx(loss_and_grads(before, X, Y)[0])
    assert losses[-1] < 0.1
    pred = (np.tanh(X @ p["W1"] + p["b1"]) @ p["W2"] + p["b2"]).ravel() > 0
    assert (pred == (Y == 1)).mean() >= 0.95
    assert all(np.array_equal(p0[k], before[k]) for k in p0)


def test_confident_mistakes_do_not_break_the_loss():
    p = params()
    p["b2"] = np.array([2000.0])
    loss, g = loss_and_grads(p, X, Y)
    assert np.isfinite(loss) and all(np.isfinite(v).all() for v in g.values())
