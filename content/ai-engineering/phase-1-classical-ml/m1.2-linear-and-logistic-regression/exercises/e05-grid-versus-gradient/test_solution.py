import numpy as np
import pytest
from solution import grid_search_line, gradient_descent_line, mse_line

rng = np.random.default_rng(0)
X = rng.uniform(-1, 1, 80)                      # temperature, centred and scaled
Y = -3 * X + 20 + rng.normal(0, 0.5, 80)        # loaves (in tens)


def test_mse_by_hand():
    assert mse_line(2, 1, [0, 1, 2], [1, 3, 4]) == pytest.approx(1 / 3)
    assert isinstance(mse_line(2, 1, [0, 1], [1, 3]), float)


def test_grid_finds_the_best_pair():
    a, b, m = grid_search_line(X, Y, np.arange(-5, 5.01, 0.5), np.arange(15, 25.01, 0.5))
    assert (a, b) == (-3.0, 20.0)
    assert m == pytest.approx(mse_line(a, b, X, Y))


def test_grid_ties_keep_the_first_pair():
    x = np.array([0.0, 0.0])
    y = np.array([1.0, 1.0])
    a, b, m = grid_search_line(x, y, np.array([2.0, -1.0, 5.0]), np.array([0.0, 1.0]))
    assert (a, b, m) == (2.0, 1.0, 0.0)          # a does not matter when x is 0


def test_history_shape_and_start():
    h = gradient_descent_line(X, Y, lr=0.1, steps=30, a0=1.0, b0=-2.0)
    assert h.shape == (31, 2)
    assert h[0].tolist() == [1.0, -2.0]


def test_one_step_by_hand():
    h = gradient_descent_line([1.0, 2.0], [2.0, 4.0], lr=0.1, steps=1)
    # err = [-2, -4]: da = 2 * mean([-2, -8]) = -10, db = 2 * mean([-2, -4]) = -6
    assert h[1] == pytest.approx([1.0, 0.6])


def test_descent_reaches_least_squares_and_loss_falls():
    h = gradient_descent_line(X, Y, lr=0.3, steps=300)
    a_ls, b_ls = np.polyfit(X, Y, 1)
    assert h[-1] == pytest.approx([a_ls, b_ls], abs=1e-3)
    losses = [mse_line(a, b, X, Y) for a, b in h]
    assert all(l2 <= l1 + 1e-12 for l1, l2 in zip(losses, losses[1:]))


def test_too_big_a_step_blows_up():
    h = gradient_descent_line(X * 10, Y, lr=0.1, steps=20)
    assert not np.all(np.isfinite(h[-1])) or abs(h[-1][0]) > 1e6
