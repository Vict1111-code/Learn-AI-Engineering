import numpy as np


def ridge_fit(X, y, alpha: float):
    if alpha < 0:
        raise ValueError("alpha must be >= 0")
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    A = np.c_[np.ones(len(X)), X]
    P = np.eye(A.shape[1]) * alpha
    P[0, 0] = 0.0
    return np.linalg.solve(A.T @ A + P, A.T @ y)
