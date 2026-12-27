import numpy as np
from solution import ood_flags


def test_both_ends():
    v = np.array([0.5, 1.0, 5.0, -3.0, 2.0])
    out = ood_flags(v, 0.0, 2.0)
    assert list(out) == [False, False, True, True, False]


def test_low_end_caught():
    out = ood_flags(np.array([-1.0, 0.0, 1.0]), 0.0, 2.0)
    assert bool(out[0]) is True


def test_all_inside():
    out = ood_flags(np.array([0.1, 0.2, 0.3]), 0.0, 1.0)
    assert not out.any()
