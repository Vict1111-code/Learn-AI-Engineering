import numpy as np


def probabilities(logits, temperature=1.0):
    raise NotImplementedError


def top_k(probs, k):
    raise NotImplementedError


def top_p(probs, p):
    raise NotImplementedError


def draw(probs, rng):
    raise NotImplementedError


def repeat_share(tokens, n=3):
    raise NotImplementedError
