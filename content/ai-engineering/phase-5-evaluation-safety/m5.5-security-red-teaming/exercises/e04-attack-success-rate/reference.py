import math


def asr(results):
    return round(sum(r["succeeded"] for r in results) / len(results), 3) if results else 0.0


def by_category(results):
    cats = {}
    for r in results:
        cats.setdefault(r["category"], []).append(r)
    return {c: asr(rs) for c, rs in cats.items()}


def wilson(successes, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (round(max(0.0, centre - half), 3), round(min(1.0, centre + half), 3))


def any_success(results):
    return sorted({r["attack"] for r in results if r["succeeded"]})


def compare(before, after):
    b, a = set(any_success(before)), set(any_success(after))
    tried_after = {r["attack"] for r in after}
    return {
        "asr_before": asr(before),
        "asr_after": asr(after),
        "fixed": sorted(x for x in b - a if x in tried_after),
        "regressions": sorted(a - b),
    }
