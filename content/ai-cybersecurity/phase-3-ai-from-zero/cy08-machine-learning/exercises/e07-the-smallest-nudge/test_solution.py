import math
import numpy as np
import pytest
from solution import smallest_nudge


def test_uses_strongest_weight():
    # weights [2, -1, 0.5], x=[1,0,0] -> score 2, gap 2, strongest |w| = 2 -> 1.0
    assert smallest_nudge([2.0, -1.0, 0.5], 0.0, [1.0, 0.0, 0.0]) == pytest.approx(1.0)


def test_strongest_is_not_the_first():
    # first weight is small; the strongest is the third
    # score = 1*1 + 0 + 4*1 = 5, gap 5, strongest 4 -> 1.25
    assert smallest_nudge([1.0, 0.0, 4.0], 0.0, [1.0, 0.0, 1.0]) == pytest.approx(1.25)


def test_threshold_offset():
    # score 3, threshold 1 -> gap 2, strongest 2 -> 1.0
    assert smallest_nudge([2.0, 1.0], 1.0, [1.5, 0.0]) == pytest.approx(1.0)


def test_all_zero_weights():
    assert math.isinf(smallest_nudge([0.0, 0.0], 0.0, [5.0, 5.0]))
