import math
import warnings

import numpy as np
import pytest
from solution import log_loss, log_loss_from_logits, logit_gradient

Y = np.array([0, 1, 1, 0, 1])
P = np.array([0.1, 0.8, 0.6, 0.5, 0.3])


def test_the_loss_of_five_applicants():
    expected = -np.mean([math.log(0.9), math.log(0.8), math.log(0.6), math.log(0.5), math.log(0.3)])
    assert log_loss(Y, P) == pytest.approx(expected)
    assert log_loss(Y, P) == pytest.approx(0.5473, abs=1e-4)


def test_knowing_nothing_and_knowing_everything():
    assert log_loss(Y, np.full(5, 0.5)) == pytest.approx(math.log(2))
    assert log_loss(Y, Y.astype(float)) == pytest.approx(0.0, abs=1e-12)


def test_confident_and_wrong_is_large_but_finite():
    loss = log_loss(np.array([1]), np.array([0.0]))
    assert math.isfinite(loss) and loss == pytest.approx(-math.log(1e-15))


def test_bad_inputs():
    with pytest.raises(ValueError):
        log_loss(np.array([0, 2]), np.array([0.1, 0.2]))
    with pytest.raises(ValueError):
        log_loss(np.array([0, 1]), np.array([0.1, 1.2]))
    with pytest.raises(ValueError):
        log_loss(np.array([0, 1]), np.array([0.1, 0.2, 0.3]))


def test_logits_give_the_same_loss_and_do_not_overflow():
    z = np.log(P / (1 - P))
    assert log_loss_from_logits(Y, z) == pytest.approx(log_loss(Y, P))
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert log_loss_from_logits(np.array([1, 0]), np.array([-800.0, 800.0])) == pytest.approx(800.0)


def test_gradient_matches_a_numerical_check():
    rng = np.random.default_rng(4)
    z = rng.normal(0, 2, size=7)
    y = (rng.random(7) < 0.5).astype(int)
    g = logit_gradient(y, z)
    assert g.shape == z.shape
    h = 1e-6
    for i in range(7):
        up, down = z.copy(), z.copy()
        up[i] += h
        down[i] -= h
        numeric = (log_loss_from_logits(y, up) - log_loss_from_logits(y, down)) / (2 * h)
        assert g[i] == pytest.approx(numeric, abs=1e-7)
