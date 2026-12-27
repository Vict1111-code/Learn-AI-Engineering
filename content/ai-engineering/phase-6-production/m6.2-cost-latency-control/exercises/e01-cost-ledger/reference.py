def request_cost(usage, prices):
    p = prices[usage["model"]]
    cached = usage.get("cached_input_tokens", 0)
    cost = ((usage["input_tokens"] - cached) * p["input"] + cached * p["cached_input"]
            + usage["output_tokens"] * p["output"]) / 1_000_000
    if usage.get("batch"):
        cost *= 0.5
    return round(cost, 6)


def ledger(records, prices):
    total, by_tenant, by_route, successes = 0.0, {}, {}, 0
    for r in records:
        c = request_cost(r, prices)
        total += c
        by_tenant[r["tenant"]] = by_tenant.get(r["tenant"], 0.0) + c
        by_route[r["route"]] = by_route.get(r["route"], 0.0) + c
        successes += bool(r["success"])
    return {
        "total": round(total, 6),
        "by_tenant": {k: round(v, 6) for k, v in by_tenant.items()},
        "by_route": {k: round(v, 6) for k, v in by_route.items()},
        "cost_per_success": round(total / successes, 6) if successes else None,
    }


def top_spenders(totals, n):
    return sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))[:n]
