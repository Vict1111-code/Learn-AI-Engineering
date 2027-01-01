import random

ALLOWED = ("A", "B", "tie")


def counts(verdicts):
    out = {v: 0 for v in ALLOWED}
    for v in verdicts:
        if v not in out:
            raise ValueError(f"unknown verdict {v!r}")
        out[v] += 1
    return out


def win_rate(verdicts):
    if not verdicts:
        raise ValueError("no verdicts")
    c = counts(verdicts)
    return round((c["B"] + 0.5 * c["tie"]) / len(verdicts), 4)


def bootstrap_interval(verdicts, rounds=1000, seed=0):
    counts(verdicts)
    if not verdicts:
        raise ValueError("no verdicts")
    value = {"B": 1.0, "tie": 0.5, "A": 0.0}
    points = [value[v] for v in verdicts]
    n = len(points)
    rng = random.Random(seed)
    results = []
    for _ in range(rounds):
        results.append(sum(points[rng.randrange(n)] for _ in range(n)) / n)
    results.sort()
    return round(results[int(0.025 * rounds)], 4), round(results[int(0.975 * rounds) - 1], 4)


def decide(verdicts, rounds=1000, seed=0):
    low, high = bootstrap_interval(verdicts, rounds, seed)
    if low > 0.5:
        return "B better"
    if high < 0.5:
        return "A better"
    return "no clear winner"
