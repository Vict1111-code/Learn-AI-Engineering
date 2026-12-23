import numpy as np
import pytest
from solution import EarlyStopper, decay_groups, dropout, smooth_labels


def test_dropout_keeps_the_average():
    x = np.ones((400, 500))
    out = dropout(x, 0.25, True, np.random.default_rng(0))
    assert set(np.unique(out)) == {0, 1 / 0.75}
    assert (out == 0).mean() == pytest.approx(0.25, abs=0.005) and out.mean() == pytest.approx(1, abs=0.01)


def test_dropout_is_off_for_prediction():
    x = np.arange(6.0)
    assert np.array_equal(dropout(x, 0.9, False, np.random.default_rng(0)), x)
    assert np.array_equal(dropout(x, 0.0, True, np.random.default_rng(0)), x)


def test_dropout_does_not_change_its_input():
    x = np.ones(100)
    dropout(x, 0.5, True, np.random.default_rng(0))
    assert (x == 1).all()


def test_dropout_refuses_impossible_shares():
    for p in (1.0, -0.1):
        with pytest.raises(ValueError):
            dropout(np.ones(2), p, True, np.random.default_rng(0))


def test_decay_groups():
    shapes = {"conv.weight": (8, 3, 3, 3), "norm.weight": (8,), "conv.bias": (8,), "head.weight": (10, 8), "scale": ()}
    assert decay_groups(shapes) == (["conv.weight", "head.weight"], ["conv.bias", "norm.weight", "scale"])


def test_smooth_labels():
    s = smooth_labels(np.array([1, 0]), 4, 0.2)
    assert s == pytest.approx(np.array([[0.05, 0.85, 0.05, 0.05], [0.85, 0.05, 0.05, 0.05]]))
    assert smooth_labels(np.array([2]), 3, 0).tolist() == [[0, 0, 1]]


def run(stopper, losses):
    for i, loss in enumerate(losses):
        if stopper.update(loss):
            return i
    return None


def test_early_stopping():
    s = EarlyStopper(patience=2)
    assert run(s, [1.0, 0.8, 0.9, 0.7, 0.75, 0.7, 0.1]) == 5      # an equal loss is not better
    assert s.best == 0.7 and s.best_step == 3


def test_a_better_loss_resets_the_waiting():
    assert run(EarlyStopper(patience=3), [1.0, 1.1, 1.1, 0.9, 1.0, 1.0]) is None


def test_min_delta():
    s = EarlyStopper(patience=3, min_delta=0.1)
    assert run(s, [1.0, 0.95, 0.92, 0.91]) == 3 and s.best == 1.0
    assert run(EarlyStopper(patience=3, min_delta=0.1), [1.0, 0.95, 0.89, 0.85, 0.8]) is None


def test_nan_is_never_better():
    nan = float("nan")
    s = EarlyStopper(patience=2)
    assert run(s, [0.5, nan, nan]) == 2 and s.best == 0.5
    assert run(EarlyStopper(patience=2), [nan, nan]) == 1
