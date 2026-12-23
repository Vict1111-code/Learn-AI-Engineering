import numpy as np
from solution import center_rows, convert_prices, pairwise_diff


def test_center_rows_zero_mean_per_row():
    a = np.array([[1.0, 2.0, 3.0], [10.0, 10.0, 10.0]])
    out = center_rows(a)
    assert out.shape == (2, 3)
    assert np.allclose(out.mean(axis=1), 0.0)
    assert out[0].tolist() == [-1.0, 0.0, 1.0]


def test_convert_prices_shape_and_values():
    out = convert_prices(np.array([100.0, 200.0]), np.array([1.0, 0.5, 2.0]))
    assert out.shape == (2, 3)
    assert out.tolist() == [[100.0, 50.0, 200.0], [200.0, 100.0, 400.0]]


def test_convert_prices_square_case_is_not_elementwise():
    # n == k: an elementwise multiply would give shape (3,), not (3, 3)
    out = convert_prices(np.array([1.0, 2.0, 3.0]), np.array([10.0, 20.0, 30.0]))
    assert out.shape == (3, 3)
    assert out[0, 2] == 30.0 and out[2, 0] == 30.0 and out[1, 1] == 40.0


def test_pairwise_diff():
    out = pairwise_diff(np.array([1, 4, 9]))
    assert out.shape == (3, 3)
    assert out[1, 0] == 3 and out[0, 1] == -3 and np.all(np.diag(out) == 0)
