import numpy as np


def split_indices(n: int, test_frac: float, seed: int, stratify=None):
    rng = np.random.default_rng(seed)
    if stratify is None:
        perm = rng.permutation(n)
        k = int(round(n * test_frac))
        test = perm[:k]
    else:
        y = np.asarray(stratify)
        if len(y) != n:
            raise ValueError("stratify must have length n")
        parts = []
        for cls in np.unique(y):
            idx = np.flatnonzero(y == cls)
            idx = rng.permutation(idx)
            parts.append(idx[: int(round(len(idx) * test_frac))])
        test = np.concatenate(parts)
    test = np.sort(test)
    train = np.setdiff1d(np.arange(n), test)
    return train, test
