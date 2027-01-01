import math

import numpy as np


def first_bad(trace):
    """(name, "nan" or "inf") of the first array that is not finite, or None."""
    for name, a in trace:
        a = np.asarray(a, dtype=float)
        if not np.isfinite(a).all():
            return name, ("nan" if np.isnan(a).any() else "inf")
    return None


def spike(norms, factor: float = 10.0, window: int = 5):
    for i in range(1, len(norms)):
        if not math.isfinite(norms[i]):
            return i
        before = [n for n in norms[max(0, i - window):i] if math.isfinite(n)]
        if before and norms[i] > factor * float(np.median(before)):
            return i
    return None


def guard(loss: float, grad_norm: float, max_norm: float) -> str:
    if not (math.isfinite(loss) and math.isfinite(grad_norm)):
        return "skip"
    if grad_norm > max_norm:
        return "clip"
    return "ok"
