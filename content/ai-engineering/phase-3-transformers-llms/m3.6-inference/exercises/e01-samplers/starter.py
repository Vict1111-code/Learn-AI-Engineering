import numpy as np


def softmax(logits, temperature=1.0):
    raise NotImplementedError


def top_k(logits, k):
    raise NotImplementedError


def top_p(logits, p):
    raise NotImplementedError


def sample(logits, rng, temperature=1.0, k=None, p=None):
    raise NotImplementedError


def entropy(logits):
    raise NotImplementedError
