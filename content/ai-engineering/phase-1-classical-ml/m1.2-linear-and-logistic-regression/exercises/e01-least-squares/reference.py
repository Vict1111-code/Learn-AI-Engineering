import numpy as np


def ols_fit(X, y):
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    A = np.c_[np.ones(len(X)), X]
    return np.linalg.lstsq(A, y, rcond=None)[0]


def predict_linear(w, X):
    w = np.asarray(w, float)
    return w[0] + np.asarray(X, float) @ w[1:]


def r2_score(y, pred) -> float:
    y = np.asarray(y, float)
    pred = np.asarray(pred, float)
    ss_res = float(np.sum((y - pred) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    if ss_tot == 0.0:
        return 1.0 if ss_res == 0.0 else 0.0
    return 1.0 - ss_res / ss_tot
