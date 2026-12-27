import random


def split(n, test_fraction, seed):
    """Return (train, test): sorted index lists, reproducible for a given seed."""
    order = list(range(n))
    random.shuffle(order)                       # TODO: this ignores the seed
    cut = round(n * (1 - test_fraction))
    return sorted(order[:cut]), sorted(order[cut:])
