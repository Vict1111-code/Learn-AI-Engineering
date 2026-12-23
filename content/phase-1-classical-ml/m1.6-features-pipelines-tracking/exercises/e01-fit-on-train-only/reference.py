import numpy as np


class NumericPrep:
    def fit(self, X):
        X = np.asarray(X, dtype=float)
        self.medians_ = np.array([
            np.median(col[~np.isnan(col)]) if (~np.isnan(col)).any() else 0.0 for col in X.T
        ])
        filled = self._fill(X)
        self.means_ = filled.mean(axis=0)
        stds = filled.std(axis=0)
        self.stds_ = np.where(stds == 0, 1.0, stds)
        return self

    def _fill(self, X):
        return np.where(np.isnan(X), self.medians_, X)

    def transform(self, X):
        if not hasattr(self, "medians_"):
            raise RuntimeError("Call fit before transform.")
        return (self._fill(np.asarray(X, dtype=float)) - self.means_) / self.stds_

    def fit_transform(self, X):
        return self.fit(X).transform(X)
