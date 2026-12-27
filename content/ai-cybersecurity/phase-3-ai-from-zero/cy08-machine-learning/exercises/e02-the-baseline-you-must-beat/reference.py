from collections import Counter


def baseline(y):
    """Most-common-label baseline: {'label': L, 'accuracy': a}."""
    if not y:
        return {"label": None, "accuracy": 0.0}
    label = sorted(Counter(y).items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
    return {"label": label, "accuracy": sum(v == label for v in y) / len(y)}
