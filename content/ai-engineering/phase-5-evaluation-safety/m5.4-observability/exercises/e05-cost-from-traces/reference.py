def span_cost(span, prices):
    if span.get("kind") != "llm":
        return 0.0
    a = span.get("attrs", {})
    model = a.get("gen_ai.request.model")
    if model not in prices:
        raise ValueError(f"no price for model {model!r}")
    p = prices[model]
    inp = a.get("gen_ai.usage.input_tokens", 0)
    cached = a.get("cached_input_tokens", 0)
    out = a.get("gen_ai.usage.output_tokens", 0)
    if cached > inp:
        raise ValueError("more cached tokens than input tokens")
    return ((inp - cached) * p["input"] + cached * p["cached_input"] + out * p["output"]) / 1_000_000


def trace_costs(spans, prices):
    out = {}
    for s in spans:
        out[s["trace_id"]] = out.get(s["trace_id"], 0.0) + span_cost(s, prices)
    return {t: round(c, 6) for t, c in out.items()}


def cost_by(spans, prices, key):
    costs = trace_costs(spans, prices)
    groups = {}
    for s in spans:
        if s.get("parent_id") is None:
            value = s.get("attrs", {}).get(key)
            g = groups.setdefault(value, [0, 0.0])
            g[0] += 1
            g[1] += costs[s["trace_id"]]
    return {v: {"requests": n, "total": round(total, 6), "per_request": round(total / n, 6)}
            for v, (n, total) in groups.items()}


def top_traces(spans, prices, n=3):
    costs = trace_costs(spans, prices)
    return sorted(costs.items(), key=lambda kv: (-kv[1], kv[0]))[:n]
