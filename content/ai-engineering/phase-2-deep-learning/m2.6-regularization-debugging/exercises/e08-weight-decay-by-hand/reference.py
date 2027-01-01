import numpy as np


def l2_penalty(weights, lam: float) -> float:
    return float(lam / 2 * sum(float(np.sum(np.asarray(w, dtype=float) ** 2)) for w in weights))


def sgd_step(w, grad, lr: float, lam: float):
    return w - lr * (grad + lam * w)


def shrink_after(lr: float, lam: float, steps: int) -> float:
    return (1 - lr * lam) ** steps


def ridge_fit(X, y, lam: float):
    X, y = np.asarray(X, dtype=float), np.asarray(y, dtype=float)
    mx, my = X.mean(axis=0), y.mean()
    Xc, yc = X - mx, y - my
    w = np.linalg.solve(Xc.T @ Xc + lam * np.eye(X.shape[1]), Xc.T @ yc)
    return w, float(my - mx @ w)
