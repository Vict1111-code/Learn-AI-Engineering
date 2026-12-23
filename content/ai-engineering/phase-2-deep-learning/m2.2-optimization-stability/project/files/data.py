"""Real handwritten digits (8x8 pixels, included in scikit-learn), with a fixed split. Do not edit.

    from data import load
    (X_train, y_train), (X_val, y_val), (X_test, y_test) = load()     # 1000, 300 and 497 rows
"""
import numpy as np
from sklearn.datasets import load_digits


def load():
    X, y = load_digits(return_X_y=True)
    X = X / 16
    i = np.random.default_rng(0).permutation(len(y))
    return tuple((X[part], y[part]) for part in (i[:1000], i[1000:1300], i[1300:]))


if __name__ == "__main__":
    for name, (X, y) in zip(("train", "val", "test"), load()):
        print(name, X.shape, "class counts:", np.bincount(y).tolist())
