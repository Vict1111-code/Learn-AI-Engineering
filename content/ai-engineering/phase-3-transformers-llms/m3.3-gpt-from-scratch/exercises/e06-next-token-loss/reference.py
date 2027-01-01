import math

import numpy as np


def log_loss(y_true, y_pred, eps=1e-15):
    y = np.asarray(y_true, dtype=float)
    p = np.clip(np.asarray(y_pred, dtype=float), eps, 1 - eps)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def next_token_loss(probs, targets, ignore=-1, eps=1e-15):
    probs = np.asarray(probs, dtype=float)
    targets = np.asarray(targets)
    keep = targets != ignore
    if not keep.any():
        raise ValueError("no position is counted")
    rows = np.arange(len(targets))[keep]
    picked = np.clip(probs[rows, targets[keep]], eps, 1 - eps)
    return float(-np.log(picked).mean())


def perplexity(loss):
    return math.exp(loss)


def uniform_loss(vocab):
    return math.log(vocab)


def first_loss_ok(loss, vocab, tolerance=0.05):
    return abs(loss - uniform_loss(vocab)) <= tolerance * uniform_loss(vocab)
