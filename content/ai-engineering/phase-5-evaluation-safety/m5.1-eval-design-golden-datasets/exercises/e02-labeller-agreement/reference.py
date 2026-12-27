def observed_agreement(a, b):
    if len(a) != len(b) or not a:
        raise ValueError("label lists must be non-empty and the same length")
    return sum(x == y for x, y in zip(a, b)) / len(a)


def cohen_kappa(a, b):
    po = observed_agreement(a, b)
    n = len(a)
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in set(a) | set(b))
    if pe == 1:
        return 1.0
    return round((po - pe) / (1 - pe), 4)


def confusions(a, b):
    out = {}
    for x, y in zip(a, b):
        if x != y:
            out[(x, y)] = out.get((x, y), 0) + 1
    return out


def to_discuss(ids, a, b, order=("correct", "partial", "wrong")):
    pos = {label: i for i, label in enumerate(order)}
    differ = [(i, abs(pos[x] - pos[y])) for i, x, y in zip(ids, a, b) if x != y]
    return [i for i, _ in sorted(differ, key=lambda t: -t[1])]


def verdict(kappa):
    if kappa >= 0.8:
        return "strong"
    if kappa >= 0.6:
        return "good"
    if kappa >= 0.4:
        return "moderate"
    return "weak"
