import numpy as np


def shift(X, dy, dx):
    X = np.asarray(X)
    N, H, W = X.shape
    out = np.zeros_like(X)
    if abs(dy) >= H or abs(dx) >= W:
        return out
    src_r = slice(max(0, -dy), H - max(0, dy))
    dst_r = slice(max(0, dy), H - max(0, -dy))
    src_c = slice(max(0, -dx), W - max(0, dx))
    dst_c = slice(max(0, dx), W - max(0, -dx))
    out[:, dst_r, dst_c] = X[:, src_r, src_c]
    return out


def robustness(predict, X, y, shifts):
    y = np.asarray(y)
    report = {}
    for dy, dx in shifts:
        pred = np.asarray(predict(shift(X, dy, dx)))
        report[(dy, dx)] = float(np.mean(pred == y))
    return report


def accuracy_drop(report):
    if (0, 0) not in report:
        raise ValueError("the report needs the unshifted accuracy at (0, 0)")
    return report[(0, 0)] - min(report.values())


def worst_shift(report):
    items = list(report.items())
    best_index = min(range(len(items)),
                     key=lambda i: (items[i][1], abs(items[i][0][0]) + abs(items[i][0][1]), i))
    return items[best_index]
