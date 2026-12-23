import numpy as np


def majority_class(y_train):
    raise NotImplementedError


def baseline_predict_classes(y_train, n):
    raise NotImplementedError


def mean_baseline(y_train, n):
    raise NotImplementedError


def median_baseline(y_train, n):
    raise NotImplementedError


def accuracy(y_true, y_pred) -> float:
    raise NotImplementedError


def mae(y_true, y_pred) -> float:
    raise NotImplementedError


def beats_baseline(model_score, baseline_score, higher_is_better=True, margin=0.0) -> bool:
    raise NotImplementedError
