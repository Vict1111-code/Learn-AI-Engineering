import math

import numpy as np


def first_bad(trace):
    """(name, "nan" or "inf") of the first array that is not finite, or None."""
    raise NotImplementedError


def spike(norms, factor: float = 10.0, window: int = 5):
    raise NotImplementedError


def guard(loss: float, grad_norm: float, max_norm: float) -> str:
    return "ok"
