from collections import Counter


def baseline(y):
    """Most-common-label baseline: {'label': L, 'accuracy': a}."""
    if not y:
        return {"label": None, "accuracy": 0.0}
    label = y[0]                                  # TODO: the most common label, not the first
    return {"label": label, "accuracy": sum(v == label for v in y) / len(y)}
