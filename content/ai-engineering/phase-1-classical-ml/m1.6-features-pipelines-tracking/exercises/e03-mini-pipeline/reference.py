import copy

import numpy as np


class MiniPipeline:
    def __init__(self, steps):
        names = [name for name, _ in steps]
        if not names or len(set(names)) != len(names):
            raise ValueError("Steps need at least one entry and unique names.")
        self._blueprint = copy.deepcopy(list(steps))
        self.steps = list(steps)

    def fit(self, X, y):
        for _, step in self.steps[:-1]:
            X = step.fit(X, y).transform(X)
        self.steps[-1][1].fit(X, y)
        return self

    def predict(self, X):
        for _, step in self.steps[:-1]:
            X = step.transform(X)
        return self.steps[-1][1].predict(X)

    def clone(self):
        return MiniPipeline(copy.deepcopy(self._blueprint))


def cross_val_scores(pipeline, X, y, folds, metric):
    X, y, folds = np.asarray(X), np.asarray(y), np.asarray(folds)
    scores = []
    for f in np.unique(folds):
        held = folds == f
        fitted = pipeline.clone().fit(X[~held], y[~held])
        scores.append(metric(y[held], fitted.predict(X[held])))
    return scores
