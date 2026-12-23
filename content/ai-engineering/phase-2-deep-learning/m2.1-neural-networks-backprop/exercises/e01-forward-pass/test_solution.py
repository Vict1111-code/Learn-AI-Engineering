import warnings

import numpy as np
import pytest
from solution import activate, count_parameters, forward, init_layers

XOR = [(np.array([[1.0, 1.0], [1.0, 1.0]]), np.array([0.0, -1.0])), (np.array([[1.0], [-2.0]]), np.array([0.0]))]
X = np.array([[0.0, 0], [0, 1], [1, 0], [1, 1]])


def test_activations():
    z = np.array([-2.0, 0.0, 3.0])
    assert activate(z, "relu").tolist() == [0, 0, 3]
    assert activate(z, "linear").tolist() == [-2, 0, 3]
    assert activate(z, "tanh") == pytest.approx(np.tanh(z))
    assert activate(z, "sigmoid") == pytest.approx([0.1192029, 0.5, 0.9525741])


def test_unknown_activation_is_refused():
    with pytest.raises(ValueError):
        activate(np.zeros(2), "rleu")


def test_sigmoid_does_not_overflow():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert activate(np.array([-1000.0, 1000.0]), "sigmoid") == pytest.approx([0, 1])


def test_two_relu_neurons_solve_xor():
    assert forward(X, XOR).ravel().tolist() == [0, 1, 1, 0]


def test_without_an_activation_it_is_one_linear_layer():
    (W1, b1), (W2, b2) = XOR
    assert forward(X, XOR, hidden="linear") == pytest.approx(X @ (W1 @ W2) + (b1 @ W2 + b2))


def test_output_activation_is_used_only_at_the_end():
    p = forward(X, XOR, output="sigmoid").ravel()
    assert p == pytest.approx([0.5, 0.7310586, 0.7310586, 0.5])


def test_shapes_and_parameter_count():
    net = init_layers([5, 16, 8, 3])
    assert [W.shape for W, _ in net] == [(5, 16), (16, 8), (8, 3)]
    assert forward(np.ones((7, 5)), net).shape == (7, 3)
    n = count_parameters(net)
    assert n == 5 * 16 + 16 + 16 * 8 + 8 + 8 * 3 + 3 and isinstance(n, int)


def test_initial_weights():
    (W, b), = init_layers([200, 300], seed=3)
    assert abs(W.std() - np.sqrt(2 / 200)) < 0.002 and abs(W.mean()) < 0.002
    assert not b.any()
    assert np.array_equal(W, init_layers([200, 300], seed=3)[0][0])
    assert not np.array_equal(W, init_layers([200, 300], seed=4)[0][0])


def test_layers_do_not_start_identical():
    net = init_layers([4, 4, 4])
    assert not np.allclose(net[0][0], net[1][0])


def test_input_is_not_changed():
    x = X.copy()
    forward(x, XOR)
    assert np.array_equal(x, X)
