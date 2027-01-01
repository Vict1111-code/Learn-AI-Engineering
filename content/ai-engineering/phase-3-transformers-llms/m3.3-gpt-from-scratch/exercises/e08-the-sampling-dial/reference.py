import numpy as np


def probabilities(logits, temperature=1.0):
    z = np.asarray(logits, dtype=float)
    if temperature < 0:
        raise ValueError("temperature must not be negative")
    if temperature == 0:
        out = np.zeros_like(z)
        out[int(np.argmax(z))] = 1.0
        return out
    z = z / temperature
    e = np.exp(z - z.max())
    return e / e.sum()


def _order(probs):
    return sorted(range(len(probs)), key=lambda i: (-probs[i], i))


def _keep(probs, chosen):
    out = np.zeros(len(probs))
    for i in chosen:
        out[i] = probs[i]
    return out / out.sum()


def top_k(probs, k):
    if k < 1:
        raise ValueError("k must be at least 1")
    probs = np.asarray(probs, dtype=float)
    return _keep(probs, _order(probs)[:k])


def top_p(probs, p):
    if not 0 < p <= 1:
        raise ValueError("p must be in (0, 1]")
    probs = np.asarray(probs, dtype=float)
    chosen, total = [], 0.0
    for i in _order(probs):
        chosen.append(i)
        total += probs[i]
        if total >= p - 1e-12:
            break
    return _keep(probs, chosen)


def draw(probs, rng):
    u = rng.random()
    running = 0.0
    for i, q in enumerate(probs):
        running += q
        if running > u:
            return i
    return len(probs) - 1


def repeat_share(tokens, n=3):
    tokens = list(tokens)
    grams = [tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)]
    if not grams:
        return 0.0
    seen, repeats = set(), 0
    for g in grams:
        if g in seen:
            repeats += 1
        seen.add(g)
    return repeats / len(grams)
