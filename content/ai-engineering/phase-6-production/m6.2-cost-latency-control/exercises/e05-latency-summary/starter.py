import math


def percentile(values, p):
    raise NotImplementedError


def summary(latencies_ms):
    """The first dashboard had only an average."""
    mean = sum(latencies_ms) / len(latencies_ms)
    return {"mean": round(mean, 1)}


def meets_slo(latencies_ms, p, limit_ms):
    raise NotImplementedError


def share_slower_than(latencies_ms, limit_ms):
    raise NotImplementedError
