import numpy as np
from solution import poison_flags

CENTRE = np.array([1.0, 1.0])


def test_catches_far_points():
    batch = np.array([[1.0, 1.0], [1.1, 0.9], [9.0, 9.0], [8.5, 9.2]])
    out = poison_flags(batch, CENTRE, 2.0)
    assert list(out) == [False, False, True, True]


def test_trusted_centre_beats_shifted_mean():
    # many planted points drag the batch mean; against the trusted centre they still stand out
    batch = np.array([[1.0, 1.0]] + [[9.0, 9.0]] * 4)
    out = poison_flags(batch, CENTRE, 2.0)
    assert bool(out[0]) is False and out[1:].all()
