from collections import Counter

import numpy as np

MISSING = "(missing)"


def _clean(v):
    return MISSING if v is None else str(v)


class OneHot:
    def __init__(self, min_count=1):
        if min_count < 1:
            raise ValueError("min_count must be at least 1")
        self.min_count = min_count
        self.categories_ = None

    def fit(self, values):
        counts = Counter(_clean(v) for v in values)
        self.categories_ = sorted(c for c, n in counts.items() if n >= self.min_count)
        return self

    def transform(self, values):
        if self.categories_ is None:
            raise RuntimeError("call fit first")
        index = {c: j for j, c in enumerate(self.categories_)}
        values = list(values)
        out = np.zeros((len(values), len(self.categories_)))
        for i, v in enumerate(values):
            j = index.get(_clean(v))
            if j is not None:
                out[i, j] = 1.0
        return out

    def fit_transform(self, values):
        values = list(values)
        return self.fit(values).transform(values)

    def feature_names(self, prefix):
        if self.categories_ is None:
            raise RuntimeError("call fit first")
        return [f"{prefix}={c}" for c in self.categories_]
