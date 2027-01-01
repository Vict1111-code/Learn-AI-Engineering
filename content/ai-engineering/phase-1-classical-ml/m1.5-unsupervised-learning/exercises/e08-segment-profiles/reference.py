import numpy as np


def profile(X, labels, columns):
    X = np.asarray(X, float)
    labels = np.asarray(labels)
    out = []
    for c in sorted(set(labels.tolist())):
        rows = X[labels == c]
        out.append({
            "cluster": c,
            "size": int(len(rows)),
            "share": len(rows) / len(X),
            "means": {col: float(rows[:, j].mean()) for j, col in enumerate(columns)},
        })
    return out


def distinctive(X, labels, columns, top=2):
    X = np.asarray(X, float)
    labels = np.asarray(labels)
    mean, std = X.mean(axis=0), X.std(axis=0)
    out = {}
    for c in sorted(set(labels.tolist())):
        rows = X[labels == c]
        zs = []
        for j, col in enumerate(columns):
            if std[j] == 0:
                continue
            zs.append((col, float((rows[:, j].mean() - mean[j]) / std[j]), j))
        zs.sort(key=lambda t: (-abs(t[1]), t[2]))
        out[c] = [(col, z) for col, z, _ in zs[:top]]
    return out


def describe(X, labels, columns, top=2):
    shares = {p["cluster"]: p["share"] for p in profile(X, labels, columns)}
    lines = []
    for c, items in distinctive(X, labels, columns, top).items():
        parts = [f"{col} {'high' if z > 0 else 'low'} ({z:+.1f} sd)" for col, z in items]
        lines.append(f"Segment {c} ({shares[c]:.0%} of customers): " + ", ".join(parts))
    return lines
