import numpy as np


def dropout(x, p, training, rng):
    if not 0 <= p < 1:
        raise ValueError(f"p must be at least 0 and below 1, got {p}")
    if not training:
        return x
    return x * (rng.random(x.shape) >= p) / (1 - p)


def decay_groups(shapes):
    decay = sorted(n for n, s in shapes.items() if len(s) >= 2)
    return decay, sorted(set(shapes) - set(decay))


def smooth_labels(y, k, eps):
    out = np.full((len(y), k), eps / k)
    out[np.arange(len(y)), y] += 1 - eps
    return out


class EarlyStopper:
    def __init__(self, patience, min_delta=0.0):
        self.patience, self.min_delta = patience, min_delta
        self.best, self.best_step, self.step = float("inf"), None, -1

    def update(self, val_loss):
        self.step += 1
        if val_loss < self.best - self.min_delta:       # always False for nan
            self.best, self.best_step = val_loss, self.step
        waited = self.step - (self.best_step if self.best_step is not None else -1)
        return waited >= self.patience
