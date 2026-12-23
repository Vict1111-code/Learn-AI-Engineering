import numpy as np


def loss_curve(X, y, lr, steps):
    w = np.zeros(X.shape[1])
    curve = [float(np.mean((X @ w - y) ** 2))]
    for _ in range(steps):
        w = w - lr * 2 * X.T @ (X @ w - y) / len(y)
        curve.append(float(np.mean((X @ w - y) ** 2)))
        if not np.isfinite(curve[-1]) or curve[-1] > 1000 * curve[0]:
            break
    return curve


def verdict(curve, steps):
    if len(curve) < steps + 1 or not curve[-1] <= curve[0]:
        return "diverged"
    ups = sum(b > a for a, b in zip(curve, curve[1:]))
    if ups > 0.1 * steps:
        return "unstable"
    earlier = curve[-1 - max(1, steps // 10)]
    return "too slow" if curve[-1] < 0.99 * earlier else "good"


def sweep(X, y, lrs, steps):
    out = {}
    for lr in lrs:
        curve = loss_curve(X, y, lr, steps)
        out[lr] = (curve[-1], verdict(curve, steps))
    return out


def best_lr(results):
    usable = {lr: loss for lr, (loss, word) in results.items() if word != "diverged"}
    if not usable:
        raise ValueError("every learning rate diverged: try smaller ones")
    return min(usable, key=usable.get)


def largest_stable_lr(X):
    return float(1 / np.linalg.eigvalsh(X.T @ X / len(X))[-1])
