import math

import pytest
from solution import flaky, pass_at_k, pass_hat_k, summarize

RESULTS = {
    "refund": [True] * 8,
    "address": [True, True, True, False, True, True, False, True],
    "cancel": [True, False, True, False, True, False, True, True],
    "invoice": [False] * 8,
}


def test_pass_at_k():
    assert pass_at_k(8, 8, 3) == 1.0
    assert pass_at_k(8, 0, 3) == 0.0
    assert math.isclose(pass_at_k(8, 6, 2), 1 - 1 / 28)
    assert math.isclose(pass_at_k(10, 3, 1), 0.3)


def test_pass_hat_k():
    assert math.isclose(pass_hat_k(8, 6, 2), 15 / 28)
    assert math.isclose(pass_hat_k(10, 3, 1), 0.3)
    assert pass_hat_k(8, 2, 3) == 0.0


def test_errors():
    with pytest.raises(ValueError):
        pass_at_k(3, 2, 4)
    with pytest.raises(ValueError):
        pass_hat_k(3, 4, 1)


def test_summarize():
    assert summarize(RESULTS, 1) == {"success_rate": 0.594, "pass_at_k": 0.594, "pass_hat_k": 0.594}
    assert summarize(RESULTS, 4) == {"success_rate": 0.594, "pass_at_k": 0.75, "pass_hat_k": 0.321}


def test_flaky():
    assert flaky(RESULTS) == ["address", "cancel"]
