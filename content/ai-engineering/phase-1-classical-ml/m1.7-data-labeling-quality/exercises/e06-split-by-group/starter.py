import random


def group_split(groups, test_share, seed=0):
    rows = list(range(len(groups)))            # placeholder: a random split by row, not by group
    random.Random(seed).shuffle(rows)
    cut = int(len(rows) * test_share)
    return sorted(rows[cut:]), sorted(rows[:cut])


def leaks(groups, train, test):
    return []


def hash_side(key, test_percent):
    raise NotImplementedError
