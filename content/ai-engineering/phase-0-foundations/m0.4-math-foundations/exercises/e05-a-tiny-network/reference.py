import numpy as np


def sigmoid(z):
    z = np.asarray(z, dtype=float)
    e = np.exp(-np.abs(z))                     # never above 1
    out = np.where(z >= 0, 1 / (1 + e), e / (1 + e))
    return out if out.ndim else float(out)


def neuron(x: np.ndarray, w: np.ndarray, b: float) -> float:
    x, w = np.asarray(x, dtype=float), np.asarray(w, dtype=float)
    if x.shape != w.shape or x.ndim != 1:
        raise ValueError(f"x {x.shape} and w {w.shape} must be 1-D and the same length")
    return float(sigmoid(x @ w + b))


def _check(name_a, a, name_b, b):
    if a.shape[-1] != b.shape[0]:
        raise ValueError(f"{name_a} {a.shape} does not fit {name_b} {b.shape}")


def forward(X, W1, b1, W2, b2) -> np.ndarray:
    X, W1, b1, W2, b2 = (np.asarray(a, dtype=float) for a in (X, W1, b1, W2, b2))
    if X.ndim != 2 or W1.ndim != 2 or W2.ndim != 2 or b1.ndim != 1 or b2.ndim != 1:
        raise ValueError(f"X {X.shape}, W1 {W1.shape}, W2 {W2.shape} must be 2-D, b1 {b1.shape}, b2 {b2.shape} 1-D")
    _check("X", X, "W1", W1)
    if W1.shape[1] != b1.shape[0]:
        raise ValueError(f"W1 {W1.shape} does not fit b1 {b1.shape}")
    _check("W1", W1, "W2", W2)
    if W2.shape[1] != b2.shape[0]:
        raise ValueError(f"W2 {W2.shape} does not fit b2 {b2.shape}")
    H = sigmoid(X @ W1 + b1)
    return sigmoid(H @ W2 + b2)
