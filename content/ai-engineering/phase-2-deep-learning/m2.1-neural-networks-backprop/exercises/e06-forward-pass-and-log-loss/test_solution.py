import math

import numpy as np
import pytest
from solution import beats_constant, constant_log_loss, forward, log_loss

# Season data (synthetic): hectares and years with the co-operative.
X = np.array([[1.5, 4.0], [0.5, 1.0], [3.0, 6.0], [2.0, 2.0]])
W1 = np.array([[0.4, -0.2], [0.3, 0.5]])
b1 = np.array([-1.0, 0.1])
w2 = np.array([1.2, 0.8])
b2 = -1.1


def sig(z):
    return 1 / (1 + math.exp(-z))


def test_forward_matches_a_hand_calculation_for_row_one():
    h1 = sig(1.5 * 0.4 + 4.0 * 0.3 - 1.0)
    h2 = sig(1.5 * -0.2 + 4.0 * 0.5 + 0.1)
    p = forward(X, W1, b1, w2, b2)
    assert p.shape == (4,)
    assert p[0] == pytest.approx(sig(1.2 * h1 + 0.8 * h2 - 1.1))
    assert np.all((p > 0) & (p < 1))


def test_log_loss_small_case():
    y = [1, 0, 1]
    p = [0.9, 0.2, 0.6]
    expected = -(math.log(0.9) + math.log(0.8) + math.log(0.6)) / 3
    assert log_loss(y, p) == pytest.approx(expected)
    assert isinstance(log_loss(y, p), float)


def test_log_loss_of_a_certain_mistake_is_large_but_finite():
    value = log_loss([1, 0], [0.0, 0.0])
    assert math.isfinite(value)
    assert value == pytest.approx(-math.log(1e-15) / 2, rel=1e-6)


def test_log_loss_refuses_bad_input():
    with pytest.raises(ValueError):
        log_loss([1, 0], [0.5])
    with pytest.raises(ValueError):
        log_loss([], [])
    with pytest.raises(ValueError):
        log_loss([1, 2], [0.5, 0.5])


def test_constant_model():
    assert constant_log_loss([1, 0, 1, 0]) == pytest.approx(math.log(2))
    share = 0.25
    expected = -(share * math.log(share) + (1 - share) * math.log(1 - share))
    assert constant_log_loss([1, 0, 0, 0]) == pytest.approx(expected)
    assert constant_log_loss([1, 1, 1]) == pytest.approx(0.0, abs=1e-12)


def test_beats_constant():
    y = [1, 0, 1, 0]
    assert beats_constant(y, [0.9, 0.1, 0.8, 0.3])
    assert not beats_constant(y, [0.5, 0.5, 0.5, 0.5])
    assert not beats_constant(y, [0.9, 0.1, 0.8, 0.3], margin=1.0)
    assert not beats_constant(y, [0.1, 0.9, 0.2, 0.7])
