import math
import numpy as np
from solution import summarize_weights


def test_basic():
    out = summarize_weights(np.array([2.0, 4.0, 0.0, -1.0, np.nan]))
    assert out["valid"] == 2
    assert out["rejected"] == 3
    assert out["mean"] == 3.0


def test_all_invalid():
    out = summarize_weights(np.array([0.0, np.nan]))
    assert out["valid"] == 0 and out["rejected"] == 2
    assert math.isnan(out["mean"])


def test_empty():
    out = summarize_weights(np.array([]))
    assert out["valid"] == 0 and out["rejected"] == 0


def test_types():
    out = summarize_weights(np.array([1.0, 2.0]))
    assert isinstance(out["valid"], int) and isinstance(out["mean"], float)
