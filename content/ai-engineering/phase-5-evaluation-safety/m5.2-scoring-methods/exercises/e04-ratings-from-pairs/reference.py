from collections import defaultdict


def expected(r_a, r_b):
    return 1 / (1 + 10 ** ((r_b - r_a) / 400))


def elo(matches, k=32, start=1000):
    rating = {}
    for a, b, score_a in matches:
        ra, rb = rating.setdefault(a, start), rating.setdefault(b, start)
        change = k * (score_a - expected(ra, rb))
        rating[a], rating[b] = ra + change, rb - change
    return {name: round(r, 1) for name, r in rating.items()}


def bradley_terry(matches, iterations=500):
    wins = defaultdict(float)
    systems = []
    for a, b, s in matches:
        for name in (a, b):
            if name not in systems:
                systems.append(name)
        wins[a] += s
        wins[b] += 1 - s
    for name in systems:
        if wins[name] == 0:
            raise ValueError(f"{name} has no wins")
    p = {name: 1.0 for name in systems}
    for _ in range(iterations):
        denom = defaultdict(float)
        for a, b, _s in matches:
            denom[a] += 1 / (p[a] + p[b])
            denom[b] += 1 / (p[a] + p[b])
        new = {name: wins[name] / denom[name] for name in systems}
        scale = len(systems) / sum(new.values())
        p = {name: v * scale for name, v in new.items()}
    return {name: round(v, 3) for name, v in p.items()}


def win_probability(strengths, a, b):
    return round(strengths[a] / (strengths[a] + strengths[b]), 3)


def ranking(ratings):
    return sorted(ratings, key=lambda name: (-ratings[name], name))
