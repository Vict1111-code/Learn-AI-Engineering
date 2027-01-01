import math

import numpy as np
import pytest
from solution import first_loss_ok, log_loss, next_token_loss, perplexity, uniform_loss

REPAID = np.array([1, 0, 1, 1, 0, 1])                         # invented customers
P_REPAY = np.array([0.9, 0.2, 0.7, 0.55, 0.4, 0.95])


def test_log_loss():
    expected = -np.mean(np.log([0.9, 0.8, 0.7, 0.55, 0.6, 0.95]))
    assert log_loss(REPAID, P_REPAY) == pytest.approx(expected)
    assert log_loss([1, 0], [1.0, 0.0]) < 1e-12
    assert log_loss([1], [0.0]) == pytest.approx(-math.log(1e-15))


def test_two_answers_are_the_same_measure():
    rows = np.stack([1 - P_REPAY, P_REPAY], axis=1)
    assert next_token_loss(rows, REPAID) == pytest.approx(log_loss(REPAID, P_REPAY))


def test_next_token_loss_and_ignore():
    probs = np.array([[0.7, 0.2, 0.1], [0.1, 0.1, 0.8], [0.3, 0.3, 0.4]])
    assert next_token_loss(probs, [0, 2, 1]) == pytest.approx(-np.mean(np.log([0.7, 0.8, 0.3])))
    assert next_token_loss(probs, [0, -1, -1]) == pytest.approx(-math.log(0.7))
    assert next_token_loss(probs, [0, 2, 9], ignore=9) == pytest.approx(-np.mean(np.log([0.7, 0.8])))
    with pytest.raises(ValueError):
        next_token_loss(probs, [-1, -1, -1])


def test_a_certain_wrong_answer_is_large_but_finite():
    loss = next_token_loss(np.array([[1.0, 0.0]]), [1])
    assert math.isfinite(loss) and loss > 30


def test_perplexity_and_uniform():
    assert uniform_loss(4096) == pytest.approx(8.3178, abs=1e-4)
    assert perplexity(uniform_loss(65)) == pytest.approx(65)
    uniform = np.full((4, 10), 0.1)
    assert next_token_loss(uniform, [1, 2, 3, 4]) == pytest.approx(uniform_loss(10))


def test_first_loss_check():
    assert first_loss_ok(8.35, 4096) and first_loss_ok(4.2, 65)
    assert not first_loss_ok(12.1, 4096) and not first_loss_ok(2.0, 4096)
