import math


def percentile(values, p):
    """Nearest rank: the smallest value with at least p percent of the values at or below it."""
    if not values:
        raise ValueError("no values")
    if not 0 < p <= 100:
        raise ValueError("p must be above 0 and at most 100")
    ordered = sorted(values)
    return ordered[math.ceil(p / 100 * len(ordered)) - 1]


def summary(latencies_ms):
    if not latencies_ms:
        raise ValueError("no values")
    n = len(latencies_ms)
    mean = sum(latencies_ms) / n
    ordered = sorted(latencies_ms)
    mid = n // 2
    median = ordered[mid] if n % 2 else (ordered[mid - 1] + ordered[mid]) / 2
    variance = sum((x - mean) ** 2 for x in latencies_ms) / n
    return {"mean": round(mean, 1), "median": round(median, 1), "variance": round(variance, 1),
            "std": round(math.sqrt(variance), 1),
            "p95": round(percentile(latencies_ms, 95), 1), "p99": round(percentile(latencies_ms, 99), 1)}


def meets_slo(latencies_ms, p, limit_ms):
    return percentile(latencies_ms, p) <= limit_ms


def share_slower_than(latencies_ms, limit_ms):
    if not latencies_ms:
        raise ValueError("no values")
    return round(sum(1 for x in latencies_ms if x > limit_ms) / len(latencies_ms), 3)
