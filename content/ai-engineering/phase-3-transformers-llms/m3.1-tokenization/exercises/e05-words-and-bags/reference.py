import re
from collections import Counter

import numpy as np


def word_tokens(text, lower=True):
    if lower:
        text = text.lower()
    return re.findall(r"\w+", text)


def build_vocab(texts, max_words):
    if max_words < 1:
        raise ValueError("max_words must be at least 1")
    counts = Counter(w for t in texts for w in word_tokens(t))
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:max_words]
    vocab = {"<unk>": 0}
    for i, (word, _) in enumerate(ranked, start=1):
        vocab[word] = i
    return vocab


def encode_words(text, vocab):
    return [vocab.get(w, 0) for w in word_tokens(text)]


def unknown_rate(texts, vocab):
    ids = [i for t in texts for i in encode_words(t, vocab)]
    if not ids:
        return 0.0
    return sum(1 for i in ids if i == 0) / len(ids)


def bag_of_words(texts, vocab):
    bag = np.zeros((len(texts), len(vocab)), dtype=int)
    for row, text in enumerate(texts):
        for i in encode_words(text, vocab):
            bag[row, i] += 1
    return bag
