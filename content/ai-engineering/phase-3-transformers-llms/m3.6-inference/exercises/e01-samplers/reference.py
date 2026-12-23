import numpy as np


def softmax(logits, temperature=1.0):
    if not temperature > 0:
        raise ValueError(f"temperature must be above 0, not {temperature}")
    z = np.asarray(logits, dtype=float) / temperature
    e = np.exp(z - z.max())
    return e / e.sum()


def top_k(logits, k):
    if k < 1:
        raise ValueError(f"k must be at least 1, not {k}")
    z = np.asarray(logits, dtype=float)
    if k >= z.size:
        return z.copy()
    border = np.sort(z)[::-1][k - 1]
    return np.where(z >= border, z, -np.inf)


def top_p(logits, p):
    if not 0 < p <= 1:
        raise ValueError(f"p must be in (0, 1], not {p}")
    z = np.asarray(logits, dtype=float)
    probs = softmax(z)
    order = np.argsort(-probs, kind="stable")
    before = np.cumsum(probs[order]) - probs[order]          # mass of all tokens ranked higher
    keep = np.zeros(z.size, dtype=bool)
    keep[order[before < p]] = True
    return np.where(keep, z, -np.inf)


def sample(logits, rng, temperature=1.0, k=None, p=None):
    z = np.asarray(logits, dtype=float)
    if temperature == 0:
        return int(np.argmax(z))
    z = z / temperature
    if k is not None:
        z = top_k(z, k)
    if p is not None:
        z = top_p(z, p)
    return int(rng.choice(z.size, p=softmax(z)))


def entropy(logits):
    probs = softmax(logits)
    nonzero = probs[probs > 0]
    return float(-(nonzero * np.log(nonzero)).sum())
