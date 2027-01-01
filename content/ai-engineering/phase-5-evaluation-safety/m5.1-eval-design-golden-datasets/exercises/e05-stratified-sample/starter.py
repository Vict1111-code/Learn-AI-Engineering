import random
from collections import defaultdict


def slice_counts(cases, key):
    """How many cases have each value of `key`."""
    raise NotImplementedError


def allocate(counts, total, minimum=1):
    """How many cases to draw from each slice: the minimum first, then the rest in proportion."""
    raise NotImplementedError


def stratified_sample(cases, key, total, minimum=1, seed=0):
    """Draw `total` cases so that every slice gets its quota. Keep the original order."""
    raise NotImplementedError
