import numpy as np


def reciprocal_rank(ranking, relevant):
    for i, doc in enumerate(ranking, 1):
        if doc in relevant:
            return 1.0 / i
    return 0.0


def paired_scores(golden, run_a, run_b):
    return [(reciprocal_rank(run_a.get(q, []), rel), reciprocal_rank(run_b.get(q, []), rel))
            for q, rel in sorted(golden.items())]


def compare(pairs):
    wins = sum(b > a for a, b in pairs)
    losses = sum(b < a for a, b in pairs)
    mean = sum(b - a for a, b in pairs) / len(pairs) if pairs else 0.0
    return {"wins": wins, "losses": losses, "ties": len(pairs) - wins - losses, "mean_diff": mean}


def bootstrap_interval(pairs, n_boot=2000, seed=0, level=0.95):
    if not pairs:
        raise ValueError("no pairs to compare")
    diffs = np.array([b - a for a, b in pairs], dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(diffs), size=(n_boot, len(diffs)))
    means = diffs[idx].mean(axis=1)
    tail = (1 - level) / 2
    low, high = np.percentile(means, [tail * 100, (1 - tail) * 100])
    return float(low), float(high)


def verdict(low, high):
    if low > 0:
        return "B is better"
    if high < 0:
        return "A is better"
    return "no clear difference"
