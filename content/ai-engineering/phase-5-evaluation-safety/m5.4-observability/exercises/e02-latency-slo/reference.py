import math


def percentile(values, q):
    if not values:
        raise ValueError("no values")
    values = sorted(values)
    if q <= 0:
        return values[0]
    return values[math.ceil(q / 100 * len(values)) - 1]


def route_summary(requests):
    routes = {}
    for r in requests:
        routes.setdefault(r["route"], []).append(r)
    out = {}
    for route, rs in routes.items():
        lat = [r["latency_ms"] for r in rs]
        out[route] = {
            "n": len(rs),
            "p50": percentile(lat, 50),
            "p95": percentile(lat, 95),
            "p99": percentile(lat, 99),
            "error_rate": round(sum(not r["ok"] for r in rs) / len(rs), 3),
        }
    return out


def slo(requests, target_ms, objective):
    good = sum(r["ok"] and r["latency_ms"] <= target_ms for r in requests) / len(requests)
    good = round(good, 4)
    return {"good_ratio": good, "met": good >= objective, "budget_used": round((1 - good) / (1 - objective), 3)}
