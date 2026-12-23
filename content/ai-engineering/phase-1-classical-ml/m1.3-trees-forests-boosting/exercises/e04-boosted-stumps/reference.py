import numpy as np


def fit_stump(x, r):
    x = np.asarray(x, float)
    r = np.asarray(r, float)
    vals = np.unique(x)
    if len(vals) < 2:
        m = float(r.mean())
        return None, m, m
    best = None
    for lo, hi in zip(vals[:-1], vals[1:]):
        t = (lo + hi) / 2.0
        left, right = r[x <= t], r[x > t]
        lv, rv = float(left.mean()), float(right.mean())
        sse = float(((left - lv) ** 2).sum() + ((right - rv) ** 2).sum())
        if best is None or sse < best[0] - 1e-12:
            best = (sse, float(t), lv, rv)
    return best[1], best[2], best[3]


def _stump_predict(stump, x):
    t, lv, rv = stump
    if t is None:
        return np.full(len(x), lv)
    return np.where(x <= t, lv, rv)


def fit_boosted(x, y, n_rounds: int, lr: float) -> dict:
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    base = float(y.mean())
    cur = np.full(len(y), base)
    stumps = []
    for _ in range(n_rounds):
        s = fit_stump(x, y - cur)
        stumps.append(s)
        cur = cur + lr * _stump_predict(s, x)
    return {"base": base, "lr": float(lr), "stumps": stumps}


def predict_boosted(model: dict, x):
    x = np.asarray(x, float)
    out = np.full(len(x), model["base"])
    for s in model["stumps"]:
        out = out + model["lr"] * _stump_predict(s, x)
    return out
