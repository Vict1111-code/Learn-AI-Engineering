from fractions import Fraction


def _counts(scores, labels, threshold):
    if len(scores) != len(labels) or not scores:
        raise ValueError("need two lists of the same, non-zero length")
    pos = [s for s, y in zip(scores, labels) if y == 1]
    neg = [s for s, y in zip(scores, labels) if y == 0]
    if not pos or not neg:
        raise ValueError("need human passes and human fails")
    tp = sum(1 for s in pos if s >= threshold)
    tn = sum(1 for s in neg if s < threshold)
    return tp, len(pos), tn, len(neg)


def rates_at(scores, labels, threshold):
    tp, p, tn, n = _counts(scores, labels, threshold)
    return round(tp / p, 4), round(tn / n, 4)


def auc(scores, labels):
    pos = [s for s, y in zip(scores, labels) if y == 1]
    neg = [s for s, y in zip(scores, labels) if y == 0]
    if not pos or not neg or len(scores) != len(labels):
        raise ValueError("need human passes and human fails")
    wins = 0.0
    for p in pos:
        for n in neg:
            wins += 1.0 if p > n else 0.5 if p == n else 0.0
    return round(wins / (len(pos) * len(neg)), 4)


def best_threshold(scores, labels, candidates=range(1, 11)):
    best, best_value = None, Fraction(-1)
    for t in candidates:
        tp, p, tn, n = _counts(scores, labels, t)
        value = (Fraction(tp, p) + Fraction(tn, n)) / 2
        if value > best_value:
            best, best_value = t, value
    return best


def evaluate(dev, test, candidates=range(1, 11)):
    t = best_threshold(*dev, candidates=candidates)
    d = rates_at(*dev, t)
    e = rates_at(*test, t)
    return {
        "threshold": t,
        "dev": {"tpr": d[0], "tnr": d[1]},
        "test": {"tpr": e[0], "tnr": e[1]},
        "test_auc": auc(*test),
    }
