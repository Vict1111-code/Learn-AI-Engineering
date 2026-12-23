import numpy as np


def _average_ranks(x):
    x = np.asarray(x, float)
    order = np.argsort(x, kind="mergesort")
    ranks = np.empty(len(x))
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and x[order[j + 1]] == x[order[i]]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1  # ranks start at 1
        i = j + 1
    return ranks


def roc_auc(y_true, scores):
    y = np.asarray(y_true).astype(int)
    n_pos, n_neg = int(y.sum()), int((1 - y).sum())
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    r = _average_ranks(scores)
    return float((r[y == 1].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg))


def roc_points(y_true, scores):
    y = np.asarray(y_true).astype(int)
    s = np.asarray(scores, float)
    n_pos, n_neg = int(y.sum()), int((1 - y).sum())
    pts = [(0.0, 0.0)]
    for t in sorted(set(s.tolist()), reverse=True):
        flagged = s >= t
        pts.append((float(np.sum(flagged & (y == 0)) / n_neg), float(np.sum(flagged & (y == 1)) / n_pos)))
    return pts
