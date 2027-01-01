import numpy as np
import pytest
from solution import best_on_grid, mse, mse_grid

KM = np.array([2.0, 5.0, 8.0, 12.0, 20.0])
COST = 150 * KM + 800                       # a perfect line: 150 naira per km, 800 to dispatch


def test_mse_of_one_pair():
    assert mse(150, 800, KM, COST) == 0.0
    assert mse(0, 0, np.array([1.0, 2.0]), np.array([3.0, 5.0])) == 17.0
    assert isinstance(mse(1, 1, KM, COST), float)


def test_grid_shape_and_entries():
    a = np.array([100.0, 150.0, 200.0])
    b = np.array([0.0, 800.0])
    g = mse_grid(KM, COST, a, b)
    assert g.shape == (3, 2)
    for i in range(3):
        for j in range(2):
            assert g[i, j] == pytest.approx(mse(a[i], b[j], KM, COST))


def test_the_bottom_of_the_grid_is_the_true_line():
    a = np.arange(0, 301, 10.0)
    b = np.arange(0, 1601, 50.0)
    assert best_on_grid(KM, COST, a, b) == (150.0, 800.0, 0.0)


def test_noisy_data_agrees_with_least_squares():
    rng = np.random.default_rng(2)
    km = rng.uniform(1, 30, 200)
    cost = 140 * km + 900 + rng.normal(0, 120, 200)
    a_ls, b_ls = np.polyfit(km, cost, 1)
    a, b, loss = best_on_grid(km, cost, np.arange(100, 181, 1.0), np.arange(500, 1301, 10.0))
    assert abs(a - a_ls) <= 1.0 and abs(b - b_ls) <= 10.0
    assert loss == pytest.approx(mse(a, b, km, cost))


def test_grid_is_not_square_on_purpose():
    g = mse_grid(KM, COST, np.linspace(0, 300, 7), np.linspace(0, 1000, 11))
    assert g.shape == (7, 11)


def test_bad_shapes():
    with pytest.raises(ValueError):
        mse_grid(KM, COST[:3], [1.0], [1.0])
    with pytest.raises(ValueError):
        best_on_grid(KM[None, :], COST[None, :], [1.0], [1.0])
