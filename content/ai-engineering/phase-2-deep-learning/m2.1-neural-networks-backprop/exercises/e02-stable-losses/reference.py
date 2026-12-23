import numpy as np


def bce_with_logits(z, y):
    return float(np.mean(np.maximum(z, 0) - z * y + np.log1p(np.exp(-np.abs(z)))))


def log_softmax(Z):
    S = Z - Z.max(axis=1, keepdims=True)
    return S - np.log(np.exp(S).sum(axis=1, keepdims=True))


def cross_entropy(Z, y):
    return float(-log_softmax(Z)[np.arange(len(y)), y].mean())


def cross_entropy_grad(Z, y):
    G = np.exp(log_softmax(Z))
    G[np.arange(len(y)), y] -= 1
    return G / len(y)
