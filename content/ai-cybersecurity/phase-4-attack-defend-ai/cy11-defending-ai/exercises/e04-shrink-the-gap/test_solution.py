import numpy as np
from solution import cap_confidence


def test_caps_high_values():
    out = cap_confidence(np.array([0.99, 0.80, 0.95, 0.60]), 0.80)
    assert list(out) == [0.80, 0.80, 0.80, 0.60]


def test_gap_shrinks():
    members = np.array([0.95, 0.99])
    non = np.array([0.80, 0.78])
    before = members.mean() - non.mean()
    after = cap_confidence(members, 0.80).mean() - cap_confidence(non, 0.80).mean()
    assert after < before


def test_below_ceiling_unchanged():
    out = cap_confidence(np.array([0.1, 0.5]), 0.9)
    assert list(out) == [0.1, 0.5]
