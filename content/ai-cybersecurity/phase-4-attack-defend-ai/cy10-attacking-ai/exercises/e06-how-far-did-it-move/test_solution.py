import numpy as np
import pytest
from solution import poisoned_centre

CLEAN = np.array([[1.0, 1.0]] * 100)
POISON = np.array([21.0, 21.0])


def test_no_poison():
    c = poisoned_centre(CLEAN, POISON, 0)
    assert c == pytest.approx([1.0, 1.0])


def test_five_percent():
    c = poisoned_centre(CLEAN, POISON, 5)   # (100*1 + 5*21)/105 = 1.952...
    assert c == pytest.approx([205/105, 205/105])


def test_count_matters():
    # 25 copies -> (100 + 525)/125 = 5.0, not ~1 as a single copy would give
    c = poisoned_centre(CLEAN, POISON, 25)
    assert c == pytest.approx([5.0, 5.0])
