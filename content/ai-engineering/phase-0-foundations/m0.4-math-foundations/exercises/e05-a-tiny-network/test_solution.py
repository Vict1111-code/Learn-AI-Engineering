import warnings

import numpy as np
import pytest
from solution import forward, neuron, sigmoid


def test_sigmoid_values():
    assert sigmoid(0) == 0.5
    np.testing.assert_allclose(sigmoid(np.array([-2.0, 0.0, 2.0])), [0.11920292, 0.5, 0.88079708], rtol=1e-7)


def test_sigmoid_does_not_overflow():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        out = sigmoid(np.array([-1000.0, 1000.0]))
    np.testing.assert_array_equal(out, [0.0, 1.0])


def test_one_neuron_by_hand():
    # 2*0 + 3*1 + 4 = 7, sigmoid(7) = 0.999088...
    assert neuron(np.array([2.0, 3.0]), np.array([0.0, 1.0]), 4) == pytest.approx(0.9990889488)
    assert isinstance(neuron(np.array([1.0]), np.array([1.0]), 0), float)
    with pytest.raises(ValueError):
        neuron(np.array([1.0, 2.0]), np.array([1.0]), 0)


def test_network_matches_three_neurons():
    W1 = np.array([[1.0, 0.5], [2.0, 1.0]])          # columns: hidden neurons h1, h2
    b1 = np.array([-1.0, 0.0])
    W2 = np.array([[2.0], [0.0]])
    b2 = np.array([1.0])
    x = np.array([2.0, 3.0])
    h1 = neuron(x, W1[:, 0], b1[0])
    h2 = neuron(x, W1[:, 1], b1[1])
    o = neuron(np.array([h1, h2]), W2[:, 0], b2[0])
    out = forward(x[None, :], W1, b1, W2, b2)
    assert out.shape == (1, 1)
    assert out[0, 0] == pytest.approx(o)


def test_many_members_at_once():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(6, 2))
    W1, b1 = rng.normal(size=(2, 3)), rng.normal(size=3)
    W2, b2 = rng.normal(size=(3, 2)), rng.normal(size=2)
    out = forward(X, W1, b1, W2, b2)
    assert out.shape == (6, 2)
    assert ((out > 0) & (out < 1)).all()
    for i in range(6):                               # row i depends only on member i
        np.testing.assert_allclose(out[i], forward(X[i:i + 1], W1, b1, W2, b2)[0])


def test_shapes_that_do_not_fit():
    X, W1, b1, W2, b2 = np.ones((4, 2)), np.ones((2, 3)), np.ones(3), np.ones((3, 1)), np.ones(1)
    with pytest.raises(ValueError, match="W1"):
        forward(X, W2, b1, W1, b2)                   # swapped weights
    with pytest.raises(ValueError):
        forward(X, W1, np.ones(2), W2, b2)
    with pytest.raises(ValueError):
        forward(X, W1, b1, W2, np.ones(2))
    with pytest.raises(ValueError):
        forward(np.ones(2), W1, b1, W2, b2)
