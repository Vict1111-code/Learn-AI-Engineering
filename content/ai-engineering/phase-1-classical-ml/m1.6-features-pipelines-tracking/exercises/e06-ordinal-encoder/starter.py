import numpy as np


class OrdinalEncoder:
    def __init__(self, order, unknown=-1.0):
        self.order = list(order)
        self.unknown = unknown

    def fit(self, values):
        self.order = sorted(set(values))        # placeholder: alphabetical order, the classic mistake
        return self

    def transform(self, values):
        return np.array([self.order.index(v) for v in values], dtype=float)

    def inverse(self, codes):
        raise NotImplementedError
