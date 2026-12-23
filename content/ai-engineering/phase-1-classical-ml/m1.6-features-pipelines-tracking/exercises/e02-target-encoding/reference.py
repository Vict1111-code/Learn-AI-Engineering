import numpy as np


def fit_encoding(cats, y, smoothing=10.0):
    cats, y = np.asarray(cats), np.asarray(y, dtype=float)
    global_mean = float(y.mean())
    mapping = {}
    for c in np.unique(cats):
        rows = y[cats == c]
        mapping[c.item()] = float((rows.sum() + smoothing * global_mean) / (len(rows) + smoothing))
    return mapping, global_mean


def apply_encoding(cats, mapping, global_mean):
    return np.array([mapping.get(c, global_mean) for c in np.asarray(cats).tolist()], dtype=float)


def out_of_fold_encoding(cats, y, folds, smoothing=10.0):
    cats, y, folds = np.asarray(cats), np.asarray(y, dtype=float), np.asarray(folds)
    out = np.empty(len(y))
    for f in np.unique(folds):
        held = folds == f
        out[held] = apply_encoding(cats[held], *fit_encoding(cats[~held], y[~held], smoothing))
    return out
