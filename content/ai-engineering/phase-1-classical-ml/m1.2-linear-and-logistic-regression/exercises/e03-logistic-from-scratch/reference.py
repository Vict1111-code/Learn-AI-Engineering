import numpy as np


def sigmoid(z):
    z = np.asarray(z, float)
    out = np.empty_like(z)
    pos = z >= 0
    out[pos] = 1.0 / (1.0 + np.exp(-z[pos]))
    ez = np.exp(z[~pos])
    out[~pos] = ez / (1.0 + ez)
    return out


def log_loss(y, p, eps: float = 1e-12) -> float:
    y = np.asarray(y, float)
    p = np.clip(np.asarray(p, float), eps, 1 - eps)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def predict_proba(w, X):
    w = np.asarray(w, float)
    return sigmoid(w[0] + np.asarray(X, float) @ w[1:])


def logistic_fit(X, y, lr: float = 0.5, steps: int = 3000, l2: float = 0.0):
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    A = np.c_[np.ones(len(X)), X]
    n = len(A)
    w = np.zeros(A.shape[1])
    for _ in range(steps):
        p = sigmoid(A @ w)
        grad = A.T @ (p - y) / n
        grad[1:] += l2 * w[1:]
        w -= lr * grad
    return w
