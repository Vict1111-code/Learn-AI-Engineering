def _check(y_true, y_pred, labels):
    if len(y_true) != len(y_pred) or not y_true:
        raise ValueError("need two lists of the same, non-zero length")
    for y in list(y_true) + list(y_pred):
        if y not in labels:
            raise ValueError(f"unknown label {y!r}")


def confusion_matrix(y_true, y_pred, labels):
    _check(y_true, y_pred, labels)
    m = [[0] * len(labels) for _ in labels]
    for t, p in zip(y_true, y_pred):
        m[labels.index(t)][labels.index(p)] += 1
    return m


def _scores(y_true, y_pred, labels):
    m = confusion_matrix(y_true, y_pred, labels)
    out = {}
    for i, lab in enumerate(labels):
        tp = m[i][i]
        predicted = sum(row[i] for row in m)
        support = sum(m[i])
        p = tp / predicted if predicted else 0.0
        r = tp / support if support else 0.0
        f = 2 * p * r / (p + r) if p + r else 0.0
        out[lab] = (p, r, f, support)
    return out


def per_class(y_true, y_pred, labels):
    return {lab: {"precision": round(p, 4), "recall": round(r, 4), "f1": round(f, 4), "support": s}
            for lab, (p, r, f, s) in _scores(y_true, y_pred, labels).items()}


def macro_f1(y_true, y_pred, labels):
    scores = _scores(y_true, y_pred, labels)
    return round(sum(f for _, _, f, _ in scores.values()) / len(labels), 4)


def top_confusions(y_true, y_pred, n=3):
    counts = {}
    for t, p in zip(y_true, y_pred):
        if t != p:
            counts[(t, p)] = counts.get((t, p), 0) + 1
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:n]
