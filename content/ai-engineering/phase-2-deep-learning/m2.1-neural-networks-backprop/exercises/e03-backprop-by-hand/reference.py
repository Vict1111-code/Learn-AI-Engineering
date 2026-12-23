import numpy as np


def loss_and_grads(p, X, y):
    n = len(X)
    H = np.tanh(X @ p["W1"] + p["b1"])
    z = (H @ p["W2"] + p["b2"]).ravel()
    e = np.exp(-np.abs(z))
    loss = float(np.mean(np.maximum(z, 0) - z * y + np.log1p(e)))
    prob = np.where(z >= 0, 1 / (1 + e), e / (1 + e))

    dz = ((prob - y) / n)[:, None]
    dZ1 = (dz @ p["W2"].T) * (1 - H ** 2)
    return loss, {"W1": X.T @ dZ1, "b1": dZ1.sum(axis=0), "W2": H.T @ dz, "b2": dz.sum(axis=0)}


def numeric_grads(f, p, h=1e-5):
    out = {}
    for name, a in p.items():
        g = np.zeros_like(a)
        for i in np.ndindex(a.shape):
            old = a[i]
            a[i] = old + h
            up = f(p)
            a[i] = old - h
            down = f(p)
            a[i] = old
            g[i] = (up - down) / (2 * h)
        out[name] = g
    return out


def max_relative_error(a, b):
    return float(max((np.abs(a[k] - b[k]) / np.maximum(np.abs(a[k]) + np.abs(b[k]), 1e-8)).max() for k in a))


def train(p, X, y, lr, steps):
    p, losses = {k: v.copy() for k, v in p.items()}, []
    for _ in range(steps):
        loss, g = loss_and_grads(p, X, y)
        losses.append(loss)
        for k in p:
            p[k] -= lr * g[k]
    return p, losses
