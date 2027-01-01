import math
import warnings

import numpy as np
import pytest
from solution import network_rows, neuron, tiny_network

HIDDEN = [([0.5, -1.0], 0.2), ([-0.3, 0.8], -0.1)]
OUTPUT = ([1.5, -2.0], 0.3)


def sig(z):
    return 1 / (1 + math.exp(-z))


def test_one_neuron_by_hand():
    # 3*0.5 + 1*(-1.0) + 0.2 = 0.7
    assert neuron([3, 1], [0.5, -1.0], 0.2) == pytest.approx(sig(0.7))
    assert neuron([3, 1], [0.5, -1.0], 0.2, "identity") == pytest.approx(0.7)
    assert isinstance(neuron([3, 1], [0.5, -1.0], 0.2), float)


def test_sigmoid_is_quiet_at_the_extremes():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        low = neuron([1000.0], [-1.0], 0.0)
        high = neuron([1000.0], [1.0], 0.0)
    assert low == pytest.approx(0.0, abs=1e-12)
    assert high == pytest.approx(1.0)


def test_bad_input_is_refused():
    with pytest.raises(ValueError):
        neuron([1, 2], [1, 2], 0, "relu6")
    with pytest.raises(ValueError):
        neuron([1, 2, 3], [1, 2], 0)


def test_tiny_network_matches_the_hand_calculation():
    x = [3.0, 1.0]
    h1 = sig(0.5 * 3 - 1.0 * 1 + 0.2)
    h2 = sig(-0.3 * 3 + 0.8 * 1 - 0.1)
    z = 1.5 * h1 - 2.0 * h2 + 0.3
    assert tiny_network(x, HIDDEN, OUTPUT) == pytest.approx(sig(z))
    assert tiny_network(x, HIDDEN, OUTPUT, "identity") == pytest.approx(z)


def test_regression_output_is_not_squeezed():
    big_out = ([40.0, 60.0], 100.0)              # kWh: far above 1
    y = tiny_network([3.0, 1.0], HIDDEN, big_out, "identity")
    assert y > 100.0
    assert tiny_network([3.0, 1.0], HIDDEN, big_out) <= 1.0


def test_rows_agree_with_one_at_a_time():
    X = np.array([[3.0, 1.0], [0.0, 0.0], [-2.0, 5.0], [10.0, -4.0], [0.5, 0.25]])
    for act in ("sigmoid", "identity"):
        rows = network_rows(X, HIDDEN, OUTPUT, act)
        assert rows.shape == (5,)
        expected = [tiny_network(x, HIDDEN, OUTPUT, act) for x in X]
        assert rows == pytest.approx(expected)


def test_three_hidden_neurons_and_three_inputs():
    hidden = [([1.0, 0.0, -1.0], 0.0), ([0.2, 0.2, 0.2], -0.5), ([0.0, -1.0, 2.0], 1.0)]
    output = ([1.0, 1.0, 1.0], -1.5)
    X = np.array([[1.0, 2.0, 3.0], [0.0, 0.0, 0.0]])
    rows = network_rows(X, hidden, output, "identity")
    assert rows == pytest.approx([tiny_network(x, hidden, output, "identity") for x in X])
