import numpy as np


def best_stump(X, y, features):
    raise NotImplementedError


def fit_forest(X, y, n_trees, max_features, seed):
    raise NotImplementedError


def predict_forest(forest, X, n_classes):
    raise NotImplementedError


def per_class_recall(y, pred, n_classes):
    raise NotImplementedError
