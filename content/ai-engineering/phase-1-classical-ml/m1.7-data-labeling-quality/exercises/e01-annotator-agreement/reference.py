from collections import Counter


def percent_agreement(a, b):
    if len(a) != len(b) or len(a) == 0:
        raise ValueError("Need two non-empty lists of the same length.")
    return sum(x == y for x, y in zip(a, b)) / len(a)


def cohen_kappa(a, b):
    po = percent_agreement(a, b)
    n, ca, cb = len(a), Counter(a), Counter(b)
    chance = sum(ca[label] * cb[label] for label in ca)      # whole numbers, so the "all the same" case is exact
    if chance == n * n:
        return 1.0
    pe = chance / (n * n)
    return (po - pe) / (1 - pe)


def disagreements(a, b):
    percent_agreement(a, b)
    counts = Counter((x, y) for x, y in zip(a, b) if x != y)
    return dict(sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))
