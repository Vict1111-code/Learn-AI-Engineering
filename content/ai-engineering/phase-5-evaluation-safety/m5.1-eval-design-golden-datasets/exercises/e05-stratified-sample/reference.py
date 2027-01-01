import random
from collections import defaultdict


def slice_counts(cases, key):
    counts = {}
    for c in cases:
        v = c.get(key)
        counts[v] = counts.get(v, 0) + 1
    return counts


def allocate(counts, total, minimum=1):
    pool = sum(counts.values())
    if total < 0 or total > pool:
        raise ValueError("total must be between 0 and the number of cases")
    names = sorted(counts, key=str)
    base = {s: min(minimum, counts[s]) for s in names}
    if sum(base.values()) > total:
        raise ValueError("the minimums do not fit in the total")
    rest = total - sum(base.values())
    cap = {s: counts[s] - base[s] for s in names}
    room = sum(cap.values())
    if rest == 0 or room == 0:
        return base
    share = {s: rest * cap[s] / room for s in names}
    out = {s: base[s] + int(share[s]) for s in names}
    left = total - sum(out.values())
    order = sorted(names, key=lambda s: (-(share[s] - int(share[s])), str(s)))
    for s in order[:left]:
        out[s] += 1
    return out


def stratified_sample(cases, key, total, minimum=1, seed=0):
    groups = defaultdict(list)
    for i, c in enumerate(cases):
        groups[c.get(key)].append(i)
    quota = allocate({s: len(v) for s, v in groups.items()}, total, minimum)
    rng = random.Random(seed)
    chosen = []
    for s in sorted(groups, key=str):
        chosen.extend(rng.sample(groups[s], quota[s]))
    return [cases[i] for i in sorted(chosen)]
