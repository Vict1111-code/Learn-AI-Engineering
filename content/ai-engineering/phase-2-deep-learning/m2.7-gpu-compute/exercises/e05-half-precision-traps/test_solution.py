import warnings

import numpy as np
import pytest
from solution import largest_safe_scale, lost_to_underflow, overflows, update_survives

GRADS = np.array([1e-11, 2e-8, 5e-8, 1e-6, 3e-3, 0.0, -4e-9, 0.5], dtype=np.float32)


def test_small_gradients_vanish_in_half_precision():
    assert lost_to_underflow(GRADS) == pytest.approx(3 / 7)          # 1e-11, 2e-8 and -4e-9; the zero does not count
    assert lost_to_underflow(np.zeros(4, dtype=np.float32)) == 0.0


def test_a_scale_brings_them_back():
    assert lost_to_underflow(GRADS, 1024.0) == pytest.approx(1 / 7)  # only 1e-11 is still too small
    assert lost_to_underflow(GRADS, 65536.0) == 0.0


def test_overflow():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert not overflows(GRADS, 65536.0)
        assert overflows(GRADS, 2.0 ** 17)                             # 0.5 * 131072 > 65504
        assert overflows(np.array([70000.0], dtype=np.float32), 1.0)


def test_the_largest_safe_scale():
    assert largest_safe_scale(GRADS) == 2.0 ** 16
    assert largest_safe_scale(np.array([1e-6], dtype=np.float32), max_power=10) == 1024.0
    assert largest_safe_scale(np.array([1e5], dtype=np.float32)) is None


def test_the_answer_never_overflows_and_doubling_does():
    rng = np.random.default_rng(0)
    g = (rng.normal(size=1000) * 1e-4).astype(np.float32)
    s = largest_safe_scale(g, max_power=40)
    assert not overflows(g, s) and overflows(g, 2 * s)


def test_updates_vanish_when_weights_are_in_16_bits():
    w = np.ones(4, dtype=np.float32)
    assert update_survives(w, np.full(4, 1e-4, dtype=np.float32)) == 0.0
    assert update_survives(w, np.full(4, 1e-2, dtype=np.float32)) == 1.0
    assert update_survives(np.array([1.0, 0.001], dtype=np.float32), np.array([1e-4, 1e-4], dtype=np.float32)) == 0.5
