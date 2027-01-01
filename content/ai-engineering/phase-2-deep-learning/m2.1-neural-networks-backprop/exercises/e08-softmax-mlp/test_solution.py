import math

import numpy as np
import pytest
from solution import init_params, loss_and_grads, predict, train


def blobs(n_per=60, seed=1):
    """Three synthetic grades: weight (kg) and colour score, standardised."""
    rng = np.random.default_rng(seed)
    centres = np.array([[1.5, 1.5], [-1.5, 1.0], [0.0, -1.8]])
    X = np.vstack([c + rng.normal(0, 0.55, (n_per, 2)) for c in centres])
    y = np.repeat(np.arange(3), n_per)
    return X, y


X, Y = blobs()


def test_init_shapes_and_scale():
    p = init_params(2, 16, 3, seed=0)
    assert p["W1"].shape == (2, 16) and p["b1"].shape == (16,)
    assert p["W2"].shape == (16, 3) and p["b2"].shape == (3,)
    rng = np.random.default_rng(0)
    assert p["W1"] == pytest.approx(rng.normal(0, 1.0, (2, 16)))   # sqrt(2 / 2) = 1
    assert p["W2"] == pytest.approx(rng.normal(0, 0.025, (16, 3)))  # 0.1 * sqrt(1 / 16)
    assert np.all(p["b1"] == 0) and np.all(p["b2"] == 0)


def test_first_loss_is_near_log_k():
    loss, _ = loss_and_grads(init_params(2, 16, 3), X, Y)
    assert abs(loss - math.log(3)) < 0.1


def test_gradients_match_central_differences():
    p = init_params(2, 5, 3, seed=3)
    p["b1"] = np.full(5, 0.1)                     # keep ReLU inputs away from 0
    Xs, ys = X[::20], Y[::20]
    _, g = loss_and_grads(p, Xs, ys)
    h = 1e-6
    for key in p:
        for idx in np.ndindex(p[key].shape):
            old = p[key][idx]
            p[key][idx] = old + h
            up, _ = loss_and_grads(p, Xs, ys)
            p[key][idx] = old - h
            down, _ = loss_and_grads(p, Xs, ys)
            p[key][idx] = old
            assert g[key][idx] == pytest.approx((up - down) / (2 * h), abs=1e-6)


def test_stable_with_huge_logits():
    p = init_params(2, 4, 3)
    p["b2"] = np.array([1000.0, 0.0, -1000.0])
    loss, g = loss_and_grads(p, X[:6], Y[:6])
    assert math.isfinite(loss) and all(np.all(np.isfinite(v)) for v in g.values())


def test_training_learns_and_leaves_input_alone():
    p0 = init_params(2, 16, 3, seed=0)
    copy = {k: v.copy() for k, v in p0.items()}
    p, losses = train(p0, X, Y, lr=0.5, steps=200)
    assert len(losses) == 200
    assert losses[-1] < 0.25 * losses[0]
    assert np.mean(predict(p, X) == Y) >= 0.95
    assert all(np.array_equal(p0[k], copy[k]) for k in p0)


def test_same_seed_same_run():
    _, a = train(init_params(2, 8, 3, seed=7), X, Y, lr=0.3, steps=20)
    _, b = train(init_params(2, 8, 3, seed=7), X, Y, lr=0.3, steps=20)
    assert a == b


def test_predict_returns_integer_classes():
    out = predict(init_params(2, 8, 3), X)
    assert out.shape == (180,) and out.dtype.kind == "i"
    assert set(out.tolist()) <= {0, 1, 2}
