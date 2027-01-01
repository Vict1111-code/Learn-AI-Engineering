import hashlib
import random


def group_split(groups, test_share, seed=0):
    if not 0 < test_share < 1:
        raise ValueError("test_share must be between 0 and 1")
    groups = list(groups)
    names = sorted(set(groups), key=str)
    random.Random(seed).shuffle(names)
    size = {}
    for g in groups:
        size[g] = size.get(g, 0) + 1
    chosen, count = set(), 0
    for g in names:
        if count >= test_share * len(groups):
            break
        chosen.add(g)
        count += size[g]
    test = [i for i, g in enumerate(groups) if g in chosen]
    train = [i for i, g in enumerate(groups) if g not in chosen]
    return train, test


def leaks(groups, train, test):
    groups = list(groups)
    return sorted({groups[i] for i in train} & {groups[i] for i in test}, key=str)


def hash_side(key, test_percent):
    if not 0 <= test_percent <= 100:
        raise ValueError("test_percent must be between 0 and 100")
    bucket = int(hashlib.md5(str(key).encode()).hexdigest(), 16) % 100
    return "test" if bucket < test_percent else "train"
