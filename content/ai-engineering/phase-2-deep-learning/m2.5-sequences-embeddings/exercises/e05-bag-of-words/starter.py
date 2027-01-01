import string
from collections import Counter

import numpy as np


def clean(text: str) -> list[str]:
    """Lower case, punctuation becomes a space, split on white space."""
    raise NotImplementedError


def drop_stop_words(tokens: list[str], stop_words: set[str]) -> list[str]:
    raise NotImplementedError


def stem(word: str) -> str:
    """Remove the first of ing, ed, es, s that fits, if at least 3 letters are left."""
    raise NotImplementedError


def bag_of_words(docs: list[list[str]], max_features: int) -> tuple[list[str], np.ndarray]:
    """(vocab in alphabetical order, counts of shape (documents, words))."""
    raise NotImplementedError


def binary(M: np.ndarray) -> np.ndarray:
    raise NotImplementedError
