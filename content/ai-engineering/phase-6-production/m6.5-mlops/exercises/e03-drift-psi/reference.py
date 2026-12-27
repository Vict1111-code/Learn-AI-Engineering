import bisect
import math


def bin_edges(reference, bins):
    s = sorted(reference)
    return [s[int(i * len(s) / bins)] for i in range(1, bins)]


def shares(values, edges):
    counts = [0] * (len(edges) + 1)
    for v in values:
        counts[bisect.bisect_right(edges, v)] += 1
    return [c / len(values) if c else 0.0001 for c in counts]


def psi(reference, current, bins=10):
    edges = bin_edges(reference, bins)
    r, c = shares(reference, edges), shares(current, edges)
    return round(sum((ci - ri) * math.log(ci / ri) for ri, ci in zip(r, c)), 4)


def ks(a, b):
    sa, sb = sorted(a), sorted(b)
    gap = 0.0
    for x in set(sa) | set(sb):
        fa = bisect.bisect_right(sa, x) / len(sa)
        fb = bisect.bisect_right(sb, x) / len(sb)
        gap = max(gap, abs(fa - fb))
    return round(gap, 4)


def oov_rate(vocab, texts):
    words = [w for t in texts for w in t.lower().split()]
    return round(sum(w not in vocab for w in words) / len(words), 4) if words else 0.0
