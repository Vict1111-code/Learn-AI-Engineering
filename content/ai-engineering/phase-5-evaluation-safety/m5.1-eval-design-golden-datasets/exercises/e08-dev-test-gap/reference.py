def confusion(y_true, y_pred):
    if len(y_true) != len(y_pred) or not y_true:
        raise ValueError("need two lists of the same, non-zero length")
    tp = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 1)
    fp = sum(1 for t, p in zip(y_true, y_pred) if t == 0 and p == 1)
    fn = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 0)
    tn = len(y_true) - tp - fp - fn
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn}


def binary_metrics(y_true, y_pred):
    c = confusion(y_true, y_pred)
    n = sum(c.values())
    precision = c["tp"] / (c["tp"] + c["fp"]) if c["tp"] + c["fp"] else 0.0
    recall = c["tp"] / (c["tp"] + c["fn"]) if c["tp"] + c["fn"] else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "accuracy": round((c["tp"] + c["tn"]) / n, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
    }


def gap_report(dev, test, max_gap=0.05):
    d, t = binary_metrics(*dev), binary_metrics(*test)
    report = {}
    for name in ("accuracy", "precision", "recall", "f1"):
        gap = round(d[name] - t[name], 4)
        report[name] = {"dev": d[name], "test": t[name], "gap": gap, "suspicious": gap > max_gap}
    return report
