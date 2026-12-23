import numpy as np


def find_leaks(train_idx, test_idx, groups=None, timestamps=None) -> dict:
    train_idx = np.asarray(train_idx, dtype=int)
    test_idx = np.asarray(test_idx, dtype=int)
    index_overlap = sorted(int(i) for i in np.intersect1d(train_idx, test_idx))
    group_overlap = []
    if groups is not None:
        g = np.asarray(groups)
        group_overlap = sorted(set(g[train_idx].tolist()) & set(g[test_idx].tolist()))
    future = False
    if timestamps is not None and len(train_idx) and len(test_idx):
        t = np.asarray(timestamps)
        future = bool(t[train_idx].max() > t[test_idx].min())
    clean = not index_overlap and not group_overlap and not future
    return {"index_overlap": index_overlap, "group_overlap": group_overlap,
            "future_in_train": future, "clean": clean}


def time_split(timestamps, cutoff):
    t = np.asarray(timestamps)
    return np.flatnonzero(t < cutoff), np.flatnonzero(t >= cutoff)
