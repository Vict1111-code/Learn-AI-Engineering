import re
from collections import Counter

import numpy as np

ENDINGS = ("ing", "ed", "es", "s")


def stem(token):
    for end in ENDINGS:
        if token.endswith(end):
            if len(token) - len(end) >= 3:
                return token[: -len(end)]
            return token
    return token


def preprocess(text, stop_words):
    text = re.sub(r"[^a-z0-9\s]", " ", text.lower())
    return [stem(t) for t in text.split() if t not in stop_words]


def build_vocabulary(token_lists, max_features):
    counts = Counter(t for tokens in token_lists for t in tokens)
    top = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:max_features]
    return sorted(word for word, _ in top)


def count_matrix(token_lists, vocabulary):
    col = {w: j for j, w in enumerate(vocabulary)}
    m = np.zeros((len(token_lists), len(vocabulary)), dtype=np.float64)
    for i, tokens in enumerate(token_lists):
        for t in tokens:
            if t in col:
                m[i, col[t]] += 1
    return m


def search(query, docs, stop_words, vocabulary, k):
    d = count_matrix([preprocess(x, stop_words) for x in docs], vocabulary)
    q = count_matrix([preprocess(query, stop_words)], vocabulary)[0]
    norms = np.linalg.norm(d, axis=1) * np.linalg.norm(q)
    dots = d @ q
    scores = np.where(norms > 0, dots / np.where(norms > 0, norms, 1.0), 0.0)
    order = sorted(range(len(docs)), key=lambda i: (-scores[i], i))[:k]
    return [(i, round(float(scores[i]), 4)) for i in order]
