import numpy as np


def majority_class(y_train):
    labels, counts = np.unique(np.asarray(y_train), return_counts=True)
    return labels[np.argmax(counts)]  # argmax picks the first (smallest) on ties


def baseline_predict_classes(y_train, n):
    return np.full(n, majority_class(y_train))


def mean_baseline(y_train, n):
    return np.full(n, float(np.mean(y_train)))


def median_baseline(y_train, n):
    return np.full(n, float(np.median(y_train)))


def accuracy(y_true, y_pred) -> float:
    return float(np.mean(np.asarray(y_true) == np.asarray(y_pred)))


def mae(y_true, y_pred) -> float:
    return float(np.mean(np.abs(np.asarray(y_true, float) - np.asarray(y_pred, float))))


def beats_baseline(model_score, baseline_score, higher_is_better=True, margin=0.0) -> bool:
    gain = model_score - baseline_score if higher_is_better else baseline_score - model_score
    return gain > margin
