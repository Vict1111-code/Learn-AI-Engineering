import math

import numpy as np


def bigram_counts(tokens, vocab):
    tokens = [int(t) for t in tokens]
    if any(t < 0 or t >= vocab for t in tokens):
        raise ValueError("token outside the vocabulary")
    counts = np.zeros((vocab, vocab), dtype=int)
    for a, b in zip(tokens, tokens[1:]):
        counts[a, b] += 1
    return counts


def bigram_probs(counts, alpha=1.0):
    c = np.asarray(counts, dtype=float) + alpha
    sums = c.sum(axis=1, keepdims=True)
    uniform = np.full_like(c, 1.0 / c.shape[1])
    return np.where(sums > 0, c / np.where(sums > 0, sums, 1.0), uniform)


def bigram_loss(probs, tokens):
    tokens = [int(t) for t in tokens]
    if len(tokens) < 2:
        raise ValueError("need at least two tokens")
    total = 0.0
    for a, b in zip(tokens, tokens[1:]):
        q = probs[a, b]
        total += math.inf if q <= 0 else -math.log(q)
    return total / (len(tokens) - 1)


def greedy_continue(probs, start, n):
    out = [int(start)]
    for _ in range(n):
        out.append(int(np.argmax(probs[out[-1]])))
    return out
