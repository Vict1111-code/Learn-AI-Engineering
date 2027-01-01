import numpy as np


def mse_line(a, b, x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    return float(np.mean((a * x + b - y) ** 2))


def grid_search_line(x, y, a_values, b_values):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    a = np.asarray(a_values, dtype=float)[:, None, None]
    b = np.asarray(b_values, dtype=float)[None, :, None]
    losses = np.mean((a * x + b - y) ** 2, axis=2)
    i, j = np.unravel_index(np.argmin(losses), losses.shape)
    return float(a_values[i]), float(b_values[j]), float(losses[i, j])


def gradient_descent_line(x, y, lr=0.1, steps=100, a0=0.0, b0=0.0):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    a, b = float(a0), float(b0)
    history = [(a, b)]
    for _ in range(steps):
        err = a * x + b - y
        da = 2 * np.mean(err * x)
        db = 2 * np.mean(err)
        a, b = a - lr * da, b - lr * db
        history.append((a, b))
    return np.array(history)
