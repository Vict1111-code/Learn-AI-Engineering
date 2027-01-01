import math


def rate(group):
    errors, requests = group
    return errors / requests if requests else 0.0


def z_score(base, canary):
    (e1, n1), (e2, n2) = base, canary
    if not n1 or not n2:
        return 0.0
    p = (e1 + e2) / (n1 + n2)
    if p in (0, 1):
        return 0.0
    return round((rate(canary) - rate(base)) / math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2)), 2)


def verdict(base, canary, max_increase=0.01, z_needed=2.0, min_requests=500):
    if canary[1] < min_requests:
        return "hold"
    if rate(canary) - rate(base) <= max_increase:
        return "promote"
    if z_score(base, canary) >= z_needed:
        return "rollback"
    return "hold"


def requests_needed(base_rate, increase, z=2.0):
    p = base_rate + increase / 2
    return math.ceil(2 * z ** 2 * p * (1 - p) / increase ** 2)
