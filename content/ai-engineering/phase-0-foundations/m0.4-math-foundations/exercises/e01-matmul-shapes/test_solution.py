import numpy as np
import pytest
from solution import matmul_shape, linear_layer


def test_shape_ok():
    assert matmul_shape((1000, 5), (5, 3)) == (1000, 3)


def test_shape_bad():
    with pytest.raises(ValueError):
        matmul_shape((5, 1000), (5, 3))


def test_linear_layer_values():
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    W = np.array([[1.0, 0.0, 1.0], [0.0, 1.0, 1.0]])
    b = np.array([10.0, 20.0, 30.0])
    out = linear_layer(X, W, b)
    assert out.shape == (2, 3)
    assert out.tolist() == [[11.0, 22.0, 33.0], [13.0, 24.0, 37.0]]


def test_linear_layer_bad_bias():
    with pytest.raises(ValueError):
        linear_layer(np.ones((2, 2)), np.ones((2, 3)), np.ones(2))


def test_square_swap_is_rejected_by_bias_check():
    with pytest.raises(ValueError):
        linear_layer(np.ones((3, 3)), np.ones((3, 2)), np.ones(3))
