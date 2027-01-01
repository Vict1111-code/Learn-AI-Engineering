import numpy as np
import pytest
from solution import diagnose, learning_curve, pick_degree, validation_curve


def data(seed, n):
    rng = np.random.default_rng(seed)
    x = rng.uniform(6, 18, n)                          # hour of the day
    y = np.sin((x - 6) / 12 * np.pi) + rng.normal(0, 0.1, n)
    return x, y


X_TR, Y_TR = data(0, 30)
X_VA, Y_VA = data(1, 200)


def test_curve_shape_and_types():
    curve = validation_curve(X_TR, Y_TR, X_VA, Y_VA, [1, 2, 3])
    assert [c[0] for c in curve] == [1, 2, 3]
    assert all(isinstance(c[1], float) and isinstance(c[2], float) for c in curve)


def test_training_error_never_rises_with_degree():
    curve = validation_curve(X_TR, Y_TR, X_VA, Y_VA, [1, 2, 4, 8, 14])
    train = [c[1] for c in curve]
    assert all(b <= a + 1e-9 for a, b in zip(train, train[1:]))


def test_the_line_underfits_and_the_wiggle_overfits():
    curve = dict((d, (t, v)) for d, t, v in validation_curve(X_TR, Y_TR, X_VA, Y_VA, [1, 2, 14]))
    assert curve[1][0] > 0.05                          # a line cannot follow the sun
    assert curve[2][1] < curve[1][1]
    assert curve[14][0] < curve[2][0]                  # best on training data...
    assert curve[14][1] > curve[2][1]                  # ...worse on new data


def test_pick_degree_prefers_the_simplest_within_tolerance():
    curve = [(1, 0.5, 0.60), (2, 0.2, 0.21), (3, 0.19, 0.20), (6, 0.1, 0.35)]
    assert pick_degree(curve) == 3
    assert pick_degree(curve, tol=0.02) == 2
    assert pick_degree(curve, tol=1.0) == 1


def test_learning_curve_uses_the_first_rows_only():
    lc = learning_curve(X_TR, Y_TR, X_VA, Y_VA, 2, [5, 30])
    assert [s for s, _, _ in lc] == [5, 30]
    full = validation_curve(X_TR, Y_TR, X_VA, Y_VA, [2])[0]
    assert lc[1][1] == pytest.approx(full[1]) and lc[1][2] == pytest.approx(full[2])
    small = validation_curve(X_TR[:5], Y_TR[:5], X_VA, Y_VA, [2])[0]
    assert lc[0][1] == pytest.approx(small[1]) and lc[0][2] == pytest.approx(small[2])


def test_more_rows_help_a_flexible_model():
    lc = learning_curve(X_TR, Y_TR, X_VA, Y_VA, 8, [10, 30])
    assert lc[0][1] < 0.001                           # 10 rows, 9 numbers: almost memorised
    assert lc[1][2] < lc[0][2] / 3                    # 30 rows: far better on new data


def test_diagnose():
    assert diagnose(0.40, 0.42, target_mse=0.1, gap_tol=0.05) == "underfit"
    assert diagnose(0.02, 0.30, target_mse=0.1, gap_tol=0.05) == "overfit"
    assert diagnose(0.05, 0.07, target_mse=0.1, gap_tol=0.05) == "good"
    assert diagnose(0.05, 0.10, target_mse=0.1, gap_tol=0.05) == "good"
