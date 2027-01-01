import numpy as np


def init_params(d, h, k, seed=0):
    rng = np.random.default_rng(seed)
    W1 = rng.normal(0, np.sqrt(2 / d), (d, h))
    W2 = rng.normal(0, 0.1 * np.sqrt(1 / h), (h, k))
    return {"W1": W1, "b1": np.zeros(h), "W2": W2, "b2": np.zeros(k)}


def _forward(p, X):
    A = X @ p["W1"] + p["b1"]
    H = np.maximum(A, 0.0)
    Z = H @ p["W2"] + p["b2"]
    return A, H, Z


def loss_and_grads(p, X, y):
    X = np.asarray(X, dtype=float)
    y = np.asarray(y).astype(int)
    n = X.shape[0]
    A, H, Z = _forward(p, X)
    Zs = Z - Z.max(axis=1, keepdims=True)
    logp = Zs - np.log(np.exp(Zs).sum(axis=1, keepdims=True))
    loss = float(-logp[np.arange(n), y].mean())
    dZ = np.exp(logp)
    dZ[np.arange(n), y] -= 1.0
    dZ /= n
    grads = {"W2": H.T @ dZ, "b2": dZ.sum(axis=0)}
    dA = (dZ @ p["W2"].T) * (A > 0)
    grads["W1"] = X.T @ dA
    grads["b1"] = dA.sum(axis=0)
    return loss, grads


def train(p, X, y, lr, steps):
    p = {key: np.array(value, dtype=float, copy=True) for key, value in p.items()}
    losses = []
    for _ in range(steps):
        loss, g = loss_and_grads(p, X, y)
        losses.append(loss)
        for key in p:
            p[key] -= lr * g[key]
    return p, losses


def predict(p, X):
    _, _, Z = _forward(p, np.asarray(X, dtype=float))
    return np.argmax(Z, axis=1).astype(int)
