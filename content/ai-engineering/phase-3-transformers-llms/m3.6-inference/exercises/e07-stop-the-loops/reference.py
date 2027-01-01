import numpy as np


def repetition_penalty(logits, previous, penalty):
    if not penalty > 0:
        raise ValueError("penalty must be above 0")
    out = np.array(logits, dtype=float)
    for t in set(int(t) for t in previous):
        out[t] = out[t] / penalty if out[t] > 0 else out[t] * penalty
    return out


def _ngrams(tokens, n):
    tokens = [int(t) for t in tokens]
    return [tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)]


def repeated_ngram_share(tokens, n):
    grams = _ngrams(tokens, n)
    if not grams:
        return 0.0
    seen, repeats = set(), 0
    for g in grams:
        repeats += g in seen
        seen.add(g)
    return repeats / len(grams)


def distinct_n(tokens, n):
    grams = _ngrams(tokens, n)
    return len(set(grams)) / len(grams) if grams else 0.0


def cut_at_stop(text, stops):
    hits = [text.find(s) for s in stops if s and s in text]
    if not hits:
        return text, False
    return text[:min(hits)], True
