import pytest
from solution import confusion_counts, precision, recall, f_beta

Y = [1, 1, 1, 0, 0, 0, 0, 0, 1, 0]
P = [1, 1, 0, 0, 1, 0, 0, 0, 0, 0]  # tp=2 fp=1 fn=2 tn=5


def test_counts_are_plain_ints_and_sum():
    c = confusion_counts(Y, P)
    assert c == (2, 1, 2, 5)
    assert all(type(v) is int for v in c)


def test_precision_recall_values():
    assert precision(Y, P) == pytest.approx(2 / 3)
    assert recall(Y, P) == pytest.approx(0.5)


def test_f1_is_harmonic_mean():
    assert f_beta(Y, P) == pytest.approx(2 * (2 / 3) * 0.5 / (2 / 3 + 0.5))


def test_beta_weights_recall_more_when_large():
    # recall (0.5) < precision (0.667): beta=2 pulls toward recall, so F2 < F1 < F0.5
    assert f_beta(Y, P, 2) < f_beta(Y, P, 1) < f_beta(Y, P, 0.5)


def test_never_flag_model_has_high_accuracy_but_zero_recall():
    y = [1] + [0] * 99
    p = [0] * 100
    tp, fp, fn, tn = confusion_counts(y, p)
    assert (tn + tp) / 100 == 0.99
    assert recall(y, p) == 0.0 and precision(y, p) == 0.0 and f_beta(y, p) == 0.0


def test_no_positives_at_all_does_not_divide_by_zero():
    assert recall([0, 0, 0], [0, 1, 0]) == 0.0
    assert precision([0, 0, 0], [0, 0, 0]) == 0.0
