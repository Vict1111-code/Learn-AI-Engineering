import math
import warnings

import numpy as np
import pytest
from solution import cross_entropy_from_logits, log_loss, log_loss_from_logits


def test_the_value_on_paper():
    assert log_loss([1, 0], [0.8, 0.1]) == pytest.approx(-(math.log(0.8) + math.log(0.9)) / 2)
    assert log_loss([1, 0, 1], [0.5, 0.5, 0.5]) == pytest.approx(math.log(2))


def test_certain_predictions_stay_finite_and_quiet():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        right = log_loss([1, 0], [1.0, 0.0])
        wrong = log_loss([1, 0], [0.0, 1.0])
    assert right == pytest.approx(0.0, abs=1e-12)
    assert math.isfinite(wrong) and wrong == pytest.approx(-math.log(1e-15), rel=1e-4)


def test_bad_inputs_are_refused():
    for y, p in (([1, 0], [0.5]), ([], []), ([1, 2], [0.5, 0.5])):
        with pytest.raises(ValueError):
            log_loss(y, p)
    with pytest.raises(ValueError):
        log_loss_from_logits([1, 0], [0.3])


def test_logits_agree_with_probabilities_where_both_work():
    y, z = np.array([1, 0, 1, 0]), np.array([2.0, -1.0, -0.5, 3.0])
    assert log_loss_from_logits(y, z) == pytest.approx(log_loss(y, 1 / (1 + np.exp(-z))))


def test_logits_never_overflow():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        value = log_loss_from_logits([1, 0, 1, 0], [1000.0, -1000.0, -1000.0, 1000.0])
    assert value == pytest.approx(500.0)                   # two perfect answers, two wrong by 1000: (0 + 0 + 1000 + 1000) / 4


def test_logits_keep_what_the_clip_would_lose():
    assert log_loss_from_logits([0], [40.0]) == pytest.approx(40.0, rel=1e-9)


def test_multiclass_cross_entropy():
    Z = np.array([[2.0, 1.0, 0.1], [0.0, 0.0, 0.0]])
    p = np.exp(Z[0]) / np.exp(Z[0]).sum()
    assert cross_entropy_from_logits(Z, [0, 2]) == pytest.approx((-math.log(p[0]) + math.log(3)) / 2)


def test_multiclass_with_huge_scores():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        value = cross_entropy_from_logits(np.array([[1000.0, 0.0], [0.0, 1000.0]]), [0, 0])
    assert value == pytest.approx(500.0)
