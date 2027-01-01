import numpy as np


def group_kfold(groups, k, seed):
    groups = np.asarray(groups)
    ids = np.array(sorted(set(groups.tolist())))
    if k < 2 or k > len(ids):
        raise ValueError("k must be between 2 and the number of groups")
    parts = np.array_split(np.random.default_rng(seed).permutation(ids), k)
    folds = []
    for part in parts:
        in_val = np.isin(groups, part)
        folds.append((np.where(~in_val)[0], np.where(in_val)[0]))
    return folds


def folds_are_clean(folds, groups):
    groups = np.asarray(groups)
    seen = []
    for train, val in folds:
        train = np.asarray(train, dtype=int)
        val = np.asarray(val, dtype=int)
        if set(groups[train].tolist()) & set(groups[val].tolist()):
            return False
        seen.extend(val.tolist())
    return sorted(seen) == list(range(len(groups)))
