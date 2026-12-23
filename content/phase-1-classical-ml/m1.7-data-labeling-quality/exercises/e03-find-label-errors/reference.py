import numpy as np


def class_thresholds(labels, probs):
    labels, probs = np.asarray(labels), np.asarray(probs, dtype=float)
    return np.array([probs[labels == j, j].mean() if (labels == j).any() else 1.0 for j in range(probs.shape[1])])


def find_label_issues(labels, probs):
    labels, probs = np.asarray(labels), np.asarray(probs, dtype=float)
    confident = np.where(probs >= class_thresholds(labels, probs), probs, -1.0)
    best = confident.argmax(axis=1)
    rows = np.flatnonzero((confident.max(axis=1) >= 0) & (best != labels))
    own = probs[rows, labels[rows]]
    return rows[np.argsort(own, kind="stable")]


def review_precision(issues, truly_wrong, top):
    first = list(issues)[:top]
    if not first:
        return 0.0
    return sum(int(i) in truly_wrong for i in first) / len(first)
