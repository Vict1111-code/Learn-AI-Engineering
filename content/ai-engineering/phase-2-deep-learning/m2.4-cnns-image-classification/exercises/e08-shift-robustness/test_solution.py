import numpy as np
import pytest
from solution import accuracy_drop, robustness, shift, worst_shift


def make_images():
    """Class 0: a bright bar in column 2. Class 1: a bright bar in column 5. 8 x 8 images."""
    X = np.zeros((6, 8, 8))
    y = np.array([0, 1, 0, 1, 0, 1])
    for i, label in enumerate(y):
        X[i, 2:6, 2 if label == 0 else 5] = 1.0
    return X, y


def column_model(X):
    """A fragile model: it looks only at columns 2 and 5, like an MLP that memorised positions."""
    return np.where(X[:, :, 2].sum(axis=1) >= X[:, :, 5].sum(axis=1), 0, 1)


X, Y = make_images()


def test_shift_moves_and_fills_with_zeros():
    img = np.arange(9.0).reshape(1, 3, 3)
    assert shift(img, 1, 0)[0].tolist() == [[0, 0, 0], [0, 1, 2], [3, 4, 5]]
    assert shift(img, 0, -1)[0].tolist() == [[1, 2, 0], [4, 5, 0], [7, 8, 0]]
    assert shift(img, -1, 1)[0].tolist() == [[0, 3, 4], [0, 6, 7], [0, 0, 0]]
    assert np.array_equal(shift(img, 0, 0), img)
    assert not shift(img, 3, 0).any() and not shift(img, 0, -5).any()


def test_shift_leaves_the_input_alone():
    before = X.copy()
    shift(X, 2, 2)
    assert np.array_equal(X, before)


def test_robustness_report():
    shifts = [(0, 0), (1, 0), (0, 1), (0, -1), (0, 3)]
    report = robustness(column_model, X, Y, shifts)
    assert list(report) == shifts
    assert report[(0, 0)] == 1.0 and report[(1, 0)] == 1.0     # moving down does not hurt this model
    assert report[(0, 1)] == 0.5 and report[(0, -1)] == 0.5      # one column sideways does
    assert report[(0, 3)] == 0.0                                # class 0 now stands where class 1 stood
    assert worst_shift(report) == ((0, 3), 0.0) and accuracy_drop(report) == 1.0
    assert all(isinstance(v, float) for v in report.values())


def test_drop_and_worst():
    report = {(0, 0): 0.91, (2, 0): 0.80, (0, 2): 0.74, (-2, -2): 0.74, (1, 1): 0.88}
    assert accuracy_drop(report) == pytest.approx(0.17)
    assert worst_shift(report) == ((0, 2), 0.74)


def test_worst_prefers_the_smaller_shift_on_ties():
    report = {(0, 0): 1.0, (3, 0): 0.5, (0, 1): 0.5}
    assert worst_shift(report) == ((0, 1), 0.5)


def test_drop_needs_the_baseline():
    with pytest.raises(ValueError):
        accuracy_drop({(1, 0): 0.9, (0, 1): 0.8})
