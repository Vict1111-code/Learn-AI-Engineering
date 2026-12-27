def metrics(y_true, y_pred):
    """Return {'precision': p, 'recall': r, 'f1': f} for the positive class 1."""
    tp = sum(t == 1 and p == 1 for t, p in zip(y_true, y_pred))
    fp = sum(t == 1 and p == 0 for t, p in zip(y_true, y_pred))   # TODO: fp is true 0, pred 1
    fn = sum(t == 0 and p == 1 for t, p in zip(y_true, y_pred))   # TODO: fn is true 1, pred 0
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": precision, "recall": recall, "f1": f1}
