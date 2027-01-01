import numpy as np
import pytest
from solution import confusion, weight_matrix, weighted_kappa


def test_confusion_counts_rows_for_a_and_columns_for_b():
    t = confusion([0, 0, 1, 2], [0, 1, 1, 2], 3)
    assert t.tolist() == [[1, 1, 0], [0, 1, 0], [0, 0, 1]]
    for bad in (([0, 3], [0, 1]), ([0, -1], [0, 1]), ([0, 1.5], [0, 1]), ([], []), ([0], [0, 1])):
        with pytest.raises(ValueError):
            confusion(*bad, 3)


def test_weight_matrices():
    assert np.allclose(weight_matrix(3, "linear"), [[0, 0.5, 1], [0.5, 0, 0.5], [1, 0.5, 0]])
    assert np.allclose(weight_matrix(3, "quadratic"), [[0, 0.25, 1], [0.25, 0, 0.25], [1, 0.25, 0]])
    with pytest.raises(ValueError):
        weight_matrix(3, "cubic")


def test_two_labels_by_hand_is_plain_kappa():
    # O = [[1, 1], [0, 2]], expected = [[0.5, 1.5], [0.5, 1.5]]: 1 - 1 / 2
    for w in ("linear", "quadratic"):
        assert weighted_kappa([0, 0, 1, 1], [0, 1, 1, 1], 2, w) == pytest.approx(0.5)


def test_four_severities_by_hand():
    a, b = [0, 1, 2, 3, 3], [0, 2, 2, 3, 1]
    assert weighted_kappa(a, b, 4, "linear") == pytest.approx(16 / 31)
    assert weighted_kappa(a, b, 4, "quadratic") == pytest.approx(36 / 61)


def test_near_misses_cost_less_than_far_misses():
    truth = [0, 1, 2, 3] * 10
    near = [min(x + 1, 3) if i % 4 == 0 else x for i, x in enumerate(truth)]
    far = [3 - x if i % 4 == 0 else x for i, x in enumerate(truth)]
    assert sum(x != y for x, y in zip(truth, near)) == sum(x != y for x, y in zip(truth, far))
    assert weighted_kappa(truth, near, 4) > weighted_kappa(truth, far, 4) + 0.3


def test_perfect_opposite_and_single_label():
    assert weighted_kappa([0, 1, 2, 3], [0, 1, 2, 3], 4) == pytest.approx(1.0)
    assert weighted_kappa([0, 3], [3, 0], 4) == pytest.approx(-1.0)
    assert weighted_kappa([2, 2, 2], [2, 2, 2], 4) == 1.0
