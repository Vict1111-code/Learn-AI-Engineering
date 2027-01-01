import string
from collections import Counter

import numpy as np

_PUNCTUATION = str.maketrans(string.punctuation, " " * len(string.punctuation))


def clean(text: str) -> list[str]:
    """Lower case, punctuation becomes a space, split on white space."""
    return text.lower().translate(_PUNCTUATION).split()


def drop_stop_words(tokens: list[str], stop_words: set[str]) -> list[str]:
    return [t for t in tokens if t not in stop_words]


def stem(word: str) -> str:
    """Remove the first of ing, ed, es, s that fits, if at least 3 letters are left."""
    for ending in ("ing", "ed", "es", "s"):
        if word.endswith(ending):
            if len(word) - len(ending) >= 3:
                return word[: -len(ending)]
            return word
    return word


def bag_of_words(docs: list[list[str]], max_features: int) -> tuple[list[str], np.ndarray]:
    """(vocab in alphabetical order, counts of shape (documents, words))."""
    total = Counter(t for doc in docs for t in doc)
    chosen = [w for w, _ in sorted(total.items(), key=lambda kv: (-kv[1], kv[0]))[:max_features]]
    vocab = sorted(chosen)
    column = {w: j for j, w in enumerate(vocab)}
    M = np.zeros((len(docs), len(vocab)), dtype=int)
    for d, doc in enumerate(docs):
        for t in doc:
            if t in column:
                M[d, column[t]] += 1
    return vocab, M


def binary(M: np.ndarray) -> np.ndarray:
    return (np.asarray(M) > 0).astype(int)
