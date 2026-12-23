import copy

import numpy as np


class MiniPipeline:
    def __init__(self, steps):
        raise NotImplementedError

    def fit(self, X, y):
        raise NotImplementedError

    def predict(self, X):
        raise NotImplementedError

    def clone(self):
        raise NotImplementedError


def cross_val_scores(pipeline, X, y, folds, metric):
    raise NotImplementedError
