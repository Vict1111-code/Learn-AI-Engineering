import re
from collections import Counter

import numpy as np


def tokenize(text):
    return re.findall(r"[a-z]+(?:[-'][a-z]+)*", text.lower())


def build_vocab(tokens, min_count):
    kept = [(w, n) for w, n in Counter(tokens).items() if n >= min_count]
    kept.sort(key=lambda wn: (-wn[1], wn[0]))
    return {"<unk>": 0} | {w: i for i, (w, _) in enumerate(kept, start=1)}


def encode(tokens, vocab):
    return [vocab.get(t, 0) for t in tokens]


def skipgram_pairs(ids, window):
    pairs = []
    for i, centre in enumerate(ids):
        for j in range(max(0, i - window), min(len(ids), i + window + 1)):
            if j != i and centre and ids[j]:
                pairs.append((centre, ids[j]))
    return pairs


def negative_distribution(counts):
    p = np.asarray(counts, dtype=float) ** 0.75
    p[0] = 0.0
    return p / p.sum()
