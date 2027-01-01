import math

import numpy as np


def _clean(v):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return None
    return str(v).strip().lower()


class OrdinalEncoder:
    def __init__(self, order, unknown=-1.0):
        cleaned = [_clean(v) for v in order]
        if not cleaned or None in cleaned or len(set(cleaned)) != len(cleaned):
            raise ValueError("order must be a non-empty list of distinct values")
        self.order = cleaned
        self.unknown = float(unknown)
        self.fitted_ = False

    def fit(self, values):
        strange = sorted({c for c in map(_clean, values) if c is not None and c not in self.order})
        if strange:
            raise ValueError(f"values not in the order: {strange}")
        self.fitted_ = True
        return self

    def transform(self, values):
        if not self.fitted_:
            raise RuntimeError("call fit first")
        index = {c: float(i) for i, c in enumerate(self.order)}
        out = []
        for v in values:
            c = _clean(v)
            out.append(np.nan if c is None else index.get(c, self.unknown))
        return np.array(out, dtype=float)

    def inverse(self, codes):
        names = []
        for x in codes:
            x = float(x)
            if math.isnan(x):
                names.append(None)
            elif x.is_integer() and 0 <= x < len(self.order):
                names.append(self.order[int(x)])
            else:
                names.append("(unknown)")
        return names
