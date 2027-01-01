import math

import numpy as np


def gd_history(x, y, lr: float, steps: int) -> list:
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    w = b = 0.0
    losses = []
    with np.errstate(over="ignore", invalid="ignore"):
        for _ in range(steps + 1):
            err = w * x + b - y
            losses.append(float(np.mean(err ** 2)))
            if len(losses) == steps + 1:
                break
            w, b = w - lr * 2 * float(np.mean(err * x)), b - lr * 2 * float(np.mean(err))
    return losses


def diagnose(losses: list, tol: float = 1e-3) -> str:
    if not all(math.isfinite(v) for v in losses) or losses[-1] > losses[0]:
        return "diverged"
    window = losses[-11:]
    if window[0] - window[-1] <= tol * losses[0]:
        return "converged"
    return "still falling"


def best_rate(x, y, rates: list, steps: int) -> float:
    runs = [(r, gd_history(x, y, r, steps)) for r in rates]
    for wanted in ("converged", "still falling"):
        ok = [(h[-1], r) for r, h in runs if diagnose(h) == wanted]
        if ok:
            return min(ok)[1]
    raise ValueError("every learning rate diverged")
