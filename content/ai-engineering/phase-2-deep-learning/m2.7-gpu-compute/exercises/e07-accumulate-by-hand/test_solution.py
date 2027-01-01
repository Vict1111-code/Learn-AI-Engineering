import numpy as np
import pytest
from solution import accumulated_grad, mse_grad, piece_weights

rng = np.random.default_rng(4)
X = rng.normal(size=(100, 3))
y = X @ np.array([1.5, -2.0, 0.5]) + 3 + rng.normal(0, 0.1, 100)
w, b = np.array([0.2, 0.1, -0.3]), 0.5


def test_gradient_by_hand():
    Xs, ys = np.array([[1.0, 0.0, 2.0]]), np.array([4.0])
    gw, gb = mse_grad(np.array([1.0, 1.0, 1.0]), 0.0, Xs, ys)         # prediction 3, error -1
    assert np.allclose(gw, [-2.0, 0.0, -4.0]) and gb == pytest.approx(-2.0)


def test_gradient_matches_a_finite_difference():
    gw, _ = mse_grad(w, b, X, y)
    loss = lambda v: np.mean((X @ v + b - y) ** 2)
    e = np.array([1e-6, 0.0, 0.0])
    assert gw[0] == pytest.approx((loss(w + e) - loss(w - e)) / 2e-6, rel=1e-5)


def test_piece_weights():
    assert piece_weights([32, 32, 32, 4]) == pytest.approx([0.32, 0.32, 0.32, 0.04])
    assert piece_weights([50, 50]) == [0.5, 0.5]


def test_uneven_pieces_give_the_full_batch_gradient():
    full = mse_grad(w, b, X, y)
    acc = accumulated_grad(w, b, X, y, [32, 32, 32, 4])
    assert np.allclose(acc[0], full[0]) and acc[1] == pytest.approx(full[1])


def test_the_plain_average_would_be_wrong():
    pieces = [(X[i:i + s], y[i:i + s]) for i, s in ((0, 32), (32, 32), (64, 32), (96, 4))]
    plain = np.mean([mse_grad(w, b, a, t)[0] for a, t in pieces], axis=0)
    assert not np.allclose(plain, mse_grad(w, b, X, y)[0])


def test_one_piece_and_many_pieces():
    full = mse_grad(w, b, X, y)
    assert np.allclose(accumulated_grad(w, b, X, y, [100])[0], full[0])
    assert np.allclose(accumulated_grad(w, b, X, y, [1] * 100)[0], full[0])


def test_the_pieces_must_cover_the_batch():
    for sizes in ([32, 32], [60, 41], [100, 0]):
        with pytest.raises(ValueError):
            accumulated_grad(w, b, X, y, sizes)
