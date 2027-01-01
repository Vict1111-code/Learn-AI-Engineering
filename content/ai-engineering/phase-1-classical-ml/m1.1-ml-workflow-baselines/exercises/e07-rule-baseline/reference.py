import numpy as np


def rule_predict(x, threshold):
    return (np.asarray(x) > threshold).astype(int)


def evaluate_rule(x, y, threshold):
    y = np.asarray(y).astype(int)
    pred = rule_predict(x, threshold)
    tp = int(np.sum((pred == 1) & (y == 1)))
    fp = int(np.sum((pred == 1) & (y == 0)))
    fn = int(np.sum((pred == 0) & (y == 1)))
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"accuracy": float(np.mean(pred == y)), "precision": float(precision),
            "recall": float(recall), "f1": float(f1)}


def fit_rule(x_train, y_train):
    values = np.unique(np.asarray(x_train))
    best_t, best_f1 = None, 0.0
    for t in values:
        f1 = evaluate_rule(x_train, y_train, t)["f1"]
        if f1 > best_f1:
            best_t, best_f1 = t, f1
    if best_t is None:
        return float(values.max())
    return float(best_t)
