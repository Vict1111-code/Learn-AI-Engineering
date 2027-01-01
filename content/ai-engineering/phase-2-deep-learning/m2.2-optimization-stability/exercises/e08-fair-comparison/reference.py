import math


def mean_and_std(values):
    values = [float(v) for v in values]
    if not values:
        raise ValueError("no values")
    n = len(values)
    mean = sum(values) / n
    if n == 1:
        return mean, 0.0
    var = sum((v - mean) ** 2 for v in values) / (n - 1)
    return mean, math.sqrt(var)


def _healthy(sweep):
    return {lr: scores for lr, scores in sweep.items()
            if scores and all(math.isfinite(float(s)) for s in scores)}


def pick_best(loss_sweep):
    ok = _healthy(loss_sweep)
    if not ok:
        raise ValueError("every learning rate diverged")
    means = {lr: mean_and_std(s)[0] for lr, s in ok.items()}
    lr = min(means, key=lambda k: (means[k], k))
    return lr, means[lr]


def stable_range(acc_sweep, within=0.01):
    ok = _healthy(acc_sweep)
    if not ok:
        return []
    means = {lr: mean_and_std(s)[0] for lr, s in ok.items()}
    best = max(means.values())
    return sorted(lr for lr, m in means.items() if m >= best - within)


def verdict(a, b, name_a="A", name_b="B"):
    ma, sa = mean_and_std(a)
    mb, sb = mean_and_std(b)
    diff = ma - mb
    se = math.sqrt(sa**2 / len(a) + sb**2 / len(b))
    if abs(diff) <= 2 * se:
        return "no clear winner"
    winner = name_a if diff > 0 else name_b
    return f"{winner} wins by {abs(diff):.3f}"
