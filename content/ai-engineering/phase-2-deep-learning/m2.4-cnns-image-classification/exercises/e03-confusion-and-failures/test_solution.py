import warnings

import numpy as np
import pytest
from solution import accept_rate, confusion, per_class, top_confusions, worst_failures

NAMES = ["shirt", "coat", "bag"]
Y = np.array([0, 0, 0, 1, 1, 2, 2, 2])
P = np.array([[0.8, 0.1, 0.1], [0.3, 0.6, 0.1], [0.05, 0.95, 0.0], [0.2, 0.7, 0.1],
              [0.5, 0.4, 0.1], [0.1, 0.0, 0.9], [0.0, 0.1, 0.9], [0.99, 0.0, 0.01]])


@pytest.fixture(autouse=True)
def warnings_are_errors():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        yield


def test_confusion_rows_are_the_truth():
    C = confusion(Y, P)
    assert C.tolist() == [[1, 2, 0], [1, 1, 0], [1, 0, 2]]
    assert np.issubdtype(C.dtype, np.integer) and C.sum() == 8


def test_confusion_keeps_classes_that_never_appear():
    assert confusion(np.array([0]), np.array([[0.9, 0.1, 0.0, 0.0]])).shape == (4, 4)


def test_recall_and_precision():
    recall, precision = per_class(confusion(Y, P))
    assert recall == pytest.approx([1 / 3, 1 / 2, 2 / 3])
    assert precision == pytest.approx([1 / 3, 1 / 3, 1])


def test_empty_rows_and_columns_give_nan():
    recall, precision = per_class(np.array([[2, 0, 1], [0, 0, 0], [0, 0, 3]]))
    assert np.isnan(recall[1]) and np.isnan(precision[1])
    assert recall[0] == pytest.approx(2 / 3) and precision[2] == pytest.approx(3 / 4)


def test_top_confusions():
    C = confusion(Y, P)
    assert top_confusions(C, NAMES, 2) == [("shirt", "coat", 2), ("coat", "shirt", 1)]
    assert len(top_confusions(C, NAMES, 10)) == 3
    assert top_confusions(np.diag([3, 4, 5]), NAMES, 5) == []


def test_worst_failures_most_confident_first():
    assert list(worst_failures(Y, P, 3)) == [7, 2, 1]
    assert list(worst_failures(Y, P, 99)) == [7, 2, 1, 4]
    assert len(worst_failures(Y[:1], P[:1], 5)) == 0


def test_accept_rate():
    assert accept_rate(Y, P, 0) == (1.0, pytest.approx(4 / 8))
    assert accept_rate(Y, P, 0.75) == (pytest.approx(5 / 8), pytest.approx(3 / 5))
    share, acc = accept_rate(Y, P, 0.999)
    assert share == 0 and np.isnan(acc)
