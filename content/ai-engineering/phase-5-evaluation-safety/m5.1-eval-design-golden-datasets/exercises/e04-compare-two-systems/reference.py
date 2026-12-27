import math
import random


def wilson(k, n, z=1.96):
    if n == 0:
        raise ValueError("no cases")
    p = k / n
    centre = p + z * z / (2 * n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    d = 1 + z * z / n
    return round((centre - half) / d, 4), round((centre + half) / d, 4)


def paired_counts(a, b):
    if len(a) != len(b):
        raise ValueError("different lengths")
    c = {"both": 0, "neither": 0, "fixed": 0, "broke": 0}
    for x, y in zip(a, b):
        c["both" if x and y else "neither" if not x and not y else "fixed" if y else "broke"] += 1
    return c


def mcnemar_exact(fixed, broke):
    n = fixed + broke
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(min(fixed, broke) + 1)) / 2 ** n
    return round(min(1.0, 2 * tail), 4)


def bootstrap_diff(a, b, rounds=2000, seed=0):
    rng = random.Random(seed)
    n = len(a)
    diffs = []
    for _ in range(rounds):
        idx = [rng.randrange(n) for _ in range(n)]
        diffs.append(sum(b[i] - a[i] for i in idx) / n)
    diffs.sort()
    return (round(diffs[int(0.025 * rounds)], 4), round(diffs[int(0.975 * rounds) - 1], 4),
            round(sum(d > 0 for d in diffs) / rounds, 4))


def decide(a, b, min_gain=0.03, alpha=0.05, seed=0):
    gain = (sum(b) - sum(a)) / len(a)
    if gain <= 0:
        return "keep"
    c = paired_counts(a, b)
    p = mcnemar_exact(c["fixed"], c["broke"])
    low, _, _ = bootstrap_diff(a, b, seed=seed)
    if gain >= min_gain and p < alpha and low > 0:
        return "switch"
    return "need more data"
