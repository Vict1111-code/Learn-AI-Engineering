import numpy as np
import pytest
from solution import balance_loss, dropped_share, moe_forward, parameter_counts, route

rng = np.random.default_rng(0)


def test_route():
    scores = np.array([[0.0, 3.0, 1.0, 2.0], [5.0, 5.0, 0.0, 1.0]])
    chosen, w = route(scores, 2)
    assert chosen.tolist() == [[1, 3], [0, 1]]
    assert np.allclose(w[0], [np.e / (np.e + 1), 1 / (np.e + 1)]) and np.allclose(w[1], 0.5)
    assert np.allclose(route(scores, 1)[1], 1)


def test_one_expert_is_an_ordinary_feed_forward_layer():
    x, router = rng.normal(size=(6, 4)), rng.normal(size=(4, 1))
    w1, w2 = rng.normal(size=(1, 4, 8)), rng.normal(size=(1, 8, 4))
    assert np.allclose(moe_forward(x, router, w1, w2, 1), np.maximum(x @ w1[0], 0) @ w2[0])


def test_moe_forward_by_hand():
    x, router = rng.normal(size=(10, 4)), rng.normal(size=(4, 5))
    w1, w2 = rng.normal(size=(5, 4, 6)), rng.normal(size=(5, 6, 4))
    chosen, w = route(x @ router, 2)
    want = np.stack([sum(w[t, j] * (np.maximum(x[t] @ w1[e], 0) @ w2[e]) for j, e in enumerate(chosen[t])) for t in range(10)])
    got = moe_forward(x, router, w1, w2, 2)
    assert got.shape == (10, 4) and np.allclose(got, want)


def test_unused_experts_are_not_calculated():
    x = np.abs(rng.normal(size=(5, 3)))
    router = np.zeros((3, 4))
    router[:, 0] = 10.0
    w1, w2 = rng.normal(size=(4, 3, 2)), rng.normal(size=(4, 2, 3))
    w1[1:] = np.nan
    assert np.isfinite(moe_forward(x, router, w1, w2, 1)).all()


def test_balance_loss():
    even = np.zeros((8, 4))
    assert balance_loss(even, np.array([[0], [1], [2], [3]] * 2)) == pytest.approx(1.0)
    biased = np.zeros((8, 4))
    biased[:, 0] = 5.0
    assert balance_loss(biased, np.zeros((8, 1), int)) > 3.5


def test_dropped_share():
    chosen = np.array([[0], [0], [0], [1]])
    assert dropped_share(chosen, 2, 1.0) == pytest.approx(0.25)
    assert dropped_share(chosen, 2, 1.5) == 0
    assert dropped_share(np.array([[0, 1], [0, 1], [0, 1]]), 4, 1.0) == pytest.approx(2 / 6)


def test_parameter_counts():
    total, active = parameter_counts(1.6e9, 5.6e9, 8, 2)
    assert total == pytest.approx(46.4e9) and active == pytest.approx(12.8e9)
    assert parameter_counts(100, 10, 4, 4) == (140, 140)
