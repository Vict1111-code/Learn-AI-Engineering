import numpy as np


def ordered_split(n, test_frac):
    n_test = int(round(n * test_frac))
    idx = np.arange(n)
    return idx[: n - n_test], idx[n - n_test:]


def _share(part, label):
    if len(part) == 0:
        return 0.0
    return float(np.mean(part == label))


def class_shares(y, train_idx, test_idx):
    y = np.asarray(y)
    tr = y[np.asarray(train_idx, dtype=int)]
    te = y[np.asarray(test_idx, dtype=int)]
    return {lab: (_share(tr, lab), _share(te, lab)) for lab in sorted(set(y.tolist()))}


def max_share_gap(y, train_idx, test_idx):
    shares = class_shares(y, train_idx, test_idx)
    return float(max(abs(a - b) for a, b in shares.values()))


def is_representative(y, train_idx, test_idx, tol=0.05):
    return max_share_gap(y, train_idx, test_idx) <= tol
