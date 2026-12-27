import numpy as np
import pytest
from solution import membership_signal


def test_clear_gap_perfect_attacker():
    r = membership_signal(np.array([0.9, 0.95, 0.88]), np.array([0.6, 0.62, 0.55]))
    assert r["gap"] == pytest.approx(0.32, abs=0.01)
    assert r["accuracy"] == pytest.approx(1.0)


def test_high_confidence_everywhere_needs_midpoint():
    # all confidences above 0.5; a fixed-0.5 threshold would call everyone a member
    r = membership_signal(np.array([0.95, 0.9]), np.array([0.7, 0.75]))
    assert r["accuracy"] == pytest.approx(1.0)


def test_no_gap_attacker_is_guessing():
    r = membership_signal(np.array([0.7, 0.7]), np.array([0.7, 0.7]))
    assert r["gap"] == pytest.approx(0.0)
