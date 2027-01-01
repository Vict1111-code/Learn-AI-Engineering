import numpy as np


def _half(grads, scale):
    return (np.asarray(grads, dtype=np.float32) * np.float32(scale)).astype(np.float16)


def lost_to_underflow(grads, scale: float = 1.0) -> float:
    g = np.asarray(grads, dtype=np.float32)
    nonzero = g != 0
    if not nonzero.any():
        return 0.0
    return float(((_half(g, scale) == 0) & nonzero).sum() / nonzero.sum())


def overflows(grads, scale: float) -> bool:
    with np.errstate(over="ignore"):
        return bool(np.isinf(_half(grads, scale)).any())


def largest_safe_scale(grads, max_power: int = 24):
    best = None
    for k in range(max_power + 1):
        if overflows(grads, 2.0 ** k):
            break
        best = 2.0 ** k
    return best


def update_survives(w, update) -> float:
    w16 = np.asarray(w, dtype=np.float32).astype(np.float16)
    u16 = np.asarray(update, dtype=np.float32).astype(np.float16)
    return float(((w16 + u16) != w16).mean())
