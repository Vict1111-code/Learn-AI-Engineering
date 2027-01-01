import numpy as np


def repetition_penalty(logits, previous, penalty):
    """New logits: used tokens move down (divide if positive, multiply if not)."""
    raise NotImplementedError


def repeated_ngram_share(tokens, n):
    raise NotImplementedError


def distinct_n(tokens, n):
    raise NotImplementedError


def cut_at_stop(text, stops):
    """(text cut before the earliest stop, whether it was cut)."""
    raise NotImplementedError
