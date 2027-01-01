def _check(scores, labels):
    if len(scores) != len(labels) or not scores:
        raise ValueError("need two lists of the same, non-zero length")


def confusion_at(scores, labels, threshold):
    _check(scores, labels)
    c = {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
    for s, y in zip(scores, labels):
        flagged = s >= threshold
        if y == 1:
            c["tp" if flagged else "fn"] += 1
        else:
            c["fp" if flagged else "tn"] += 1
    return c


def report(scores, labels, threshold):
    c = confusion_at(scores, labels, threshold)
    n = len(scores)
    p = c["tp"] / (c["tp"] + c["fp"]) if c["tp"] + c["fp"] else 0.0
    r = c["tp"] / (c["tp"] + c["fn"]) if c["tp"] + c["fn"] else 0.0
    fpr = c["fp"] / (c["fp"] + c["tn"]) if c["fp"] + c["tn"] else 0.0
    return {
        "precision": round(p, 4),
        "recall": round(r, 4),
        "fpr": round(fpr, 4),
        "accuracy": round((c["tp"] + c["tn"]) / n, 4),
        "never_flag_accuracy": round((c["fp"] + c["tn"]) / n, 4),
    }


def roc_auc(scores, labels):
    _check(scores, labels)
    pos = [s for s, y in zip(scores, labels) if y == 1]
    neg = [s for s, y in zip(scores, labels) if y == 0]
    if not pos or not neg:
        raise ValueError("need both classes")
    total = sum(1.0 if p > q else 0.5 if p == q else 0.0 for p in pos for q in neg)
    return round(total / (len(pos) * len(neg)), 4)


def threshold_for_fpr(scores, labels, max_fpr):
    _check(scores, labels)
    best = None
    for t in sorted(set(scores)):
        c = confusion_at(scores, labels, t)
        negatives = c["fp"] + c["tn"]
        fpr = c["fp"] / negatives if negatives else 0.0
        if fpr <= max_fpr:
            best = t
            break
    if best is None:
        best = max(scores) + 1
    return best, report(scores, labels, best)["recall"]
