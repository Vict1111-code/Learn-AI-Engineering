import numpy as np


def steps_per_epoch(n_rows, batch_size, drop_last=False):
    if drop_last:
        return n_rows // batch_size
    return -(-n_rows // batch_size)


def total_steps(n_rows, batch_size, epochs, drop_last=False):
    return steps_per_epoch(n_rows, batch_size, drop_last) * epochs


class Loader:
    def __init__(self, X, y, batch_size, shuffle=False, seed=0, drop_last=False):
        self.X = np.asarray(X)
        self.y = np.asarray(y)
        if len(self.X) != len(self.y):
            raise ValueError("X and y must have the same number of rows")
        if batch_size < 1:
            raise ValueError("batch_size must be at least 1")
        self.batch_size = int(batch_size)
        self.shuffle = shuffle
        self.drop_last = drop_last
        self.rng = np.random.default_rng(seed)

    def __len__(self):
        return steps_per_epoch(len(self.X), self.batch_size, self.drop_last)

    def __iter__(self):
        n = len(self.X)
        order = self.rng.permutation(n) if self.shuffle else np.arange(n)
        for k in range(len(self)):
            idx = order[k * self.batch_size:(k + 1) * self.batch_size]
            yield self.X[idx], self.y[idx]
