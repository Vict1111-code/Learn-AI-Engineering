import numpy as np
import pytest
from solution import adam_l2, adamw, decay_factor

W0 = np.array([100.0, 0.01, -5.0])


def zero(w):
    return np.zeros_like(w)


def test_decay_factor():
    assert decay_factor(0.01, 0.1, 0) == 1.0
    assert decay_factor(0.01, 0.1, 100) == pytest.approx(0.999**100)


def test_adamw_with_zero_gradient_shrinks_by_a_fraction():
    w = adamw(W0, zero, lr=0.01, wd=0.1, steps=100)
    assert w == pytest.approx(W0 * decay_factor(0.01, 0.1, 100))


def test_adam_l2_moves_each_weight_by_about_lr_per_step():
    w = adam_l2(W0, zero, lr=0.01, wd=0.1, steps=1)
    assert w == pytest.approx(W0 - 0.01 * np.sign(W0), abs=1e-6)
    w10 = adam_l2(W0, zero, lr=0.01, wd=0.1, steps=10)
    assert w10[0] == pytest.approx(100 - 0.1, abs=1e-3)          # the large weight barely moves
    assert abs(w10[1]) < 0.01                                      # the small one has crossed zero or landed near it


def test_the_two_methods_disagree():
    a = adam_l2(W0, zero, lr=0.01, wd=0.1, steps=50)
    b = adamw(W0, zero, lr=0.01, wd=0.1, steps=50)
    assert abs(a[0] - b[0]) > 0.1


def test_no_decay_means_plain_adam_for_both():
    def grad(w):
        return 2 * (w - np.array([1.0, 2.0, 3.0]))
    a = adam_l2(W0, grad, lr=0.05, wd=0.0, steps=30)
    b = adamw(W0, grad, lr=0.05, wd=0.0, steps=30)
    assert a == pytest.approx(b)
    assert not np.allclose(a, W0)


def test_input_is_not_changed():
    w = W0.copy()
    adam_l2(w, zero, 0.01, 0.1, 5)
    adamw(w, zero, 0.01, 0.1, 5)
    assert np.array_equal(w, W0)
