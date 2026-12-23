"""Two real datasets that come with scikit-learn, with fixed splits (60% train, 20% validation, 20% test). Do not edit.

    from data import load
    train, val, test = load("digits")      # or "cancer". Each part is (X, y) as NumPy arrays, X not scaled yet
"""
import numpy as np
from sklearn.datasets import load_breast_cancer, load_digits

SOURCES = {"digits": load_digits, "cancer": load_breast_cancer}


def load(name):
    X, y = SOURCES[name](return_X_y=True)
    order = np.random.default_rng(0).permutation(len(y))
    a, b = int(0.6 * len(y)), int(0.8 * len(y))
    return tuple((X[i].astype("float32"), y[i].astype("int64")) for i in (order[:a], order[a:b], order[b:]))


if __name__ == "__main__":
    for name in SOURCES:
        print(name, [(X.shape, np.bincount(y).tolist()) for X, y in load(name)])
