def _share(a, b):
    return a / b if b else 0.0


def f1_from(precision, recall):
    return _share(2 * precision * recall, precision + recall)


def metrics(tp, fp, fn, tn):
    if min(tp, fp, fn, tn) < 0 or tp + fp + fn + tn == 0:
        raise ValueError("counts must be non-negative and not all 0")
    precision, recall = _share(tp, tp + fp), _share(tp, tp + fn)
    return {"accuracy": (tp + tn) / (tp + fp + fn + tn), "precision": precision,
            "recall": recall, "f1": f1_from(precision, recall)}


def mismatches(reported, tp, fp, fn, tn, decimals=1):
    mine = metrics(tp, fp, fn, tn)
    tolerance = 0.5 * 10 ** -decimals + 1e-9
    return sorted(k for k, v in reported.items() if abs(100 * mine[k] - v) > tolerance)


def micro_and_macro_f1(per_class):
    tp = sum(c[0] for c in per_class)
    fp = sum(c[1] for c in per_class)
    fn = sum(c[2] for c in per_class)
    micro = f1_from(_share(tp, tp + fp), _share(tp, tp + fn))
    macro = sum(f1_from(_share(a, a + b), _share(a, a + c)) for a, b, c in per_class) / len(per_class)
    return micro, macro
