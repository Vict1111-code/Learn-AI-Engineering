import numpy as np


def pav(values):
    blocks = []                                    # [sum, count]
    for v in np.asarray(values, dtype=float).tolist():
        blocks.append([v, 1])
        while len(blocks) > 1 and blocks[-1][0] / blocks[-1][1] < blocks[-2][0] / blocks[-2][1]:
            s, c = blocks.pop()
            blocks[-1][0] += s
            blocks[-1][1] += c
    out = []
    for s, c in blocks:
        out.extend([s / c] * c)
    return np.array(out, dtype=float)


def fit_isotonic(scores, y):
    scores = np.asarray(scores, dtype=float)
    order = np.argsort(scores, kind="stable")
    return scores[order], pav(np.asarray(y, dtype=float)[order])


def apply_isotonic(model, new_scores):
    xs, fitted = model
    idx = np.searchsorted(xs, np.asarray(new_scores, dtype=float), side="right") - 1
    return fitted[np.clip(idx, 0, None)]
