def stable_first(blocks, is_volatile):
    """Move the blocks that change on every request to the end, keeping the order within each group."""
    return [b for b in blocks if not is_volatile(b)] + [b for b in blocks if is_volatile(b)]


def simulate(requests, prices, ttl=300):
    """requests: [{"t", "blocks": [(text, tokens), ...], "output_tokens"}], in time order."""
    cache = {}                                  # prefix of block texts -> last time it was used
    per_request, cost, cached_total, input_total = [], 0.0, 0, 0
    for r in requests:
        texts = tuple(text for text, _ in r["blocks"])
        cached = 0
        for i in range(len(texts), 0, -1):
            last = cache.get(texts[:i])
            if last is not None and r["t"] - last <= ttl:
                cached = sum(tokens for _, tokens in r["blocks"][:i])
                break
        for i in range(1, len(texts) + 1):
            cache[texts[:i]] = r["t"]
        total_in = sum(tokens for _, tokens in r["blocks"])
        cost += (cached * prices["cached_input"] + (total_in - cached) * prices["input"]
                 + r["output_tokens"] * prices["output"]) / 1e6
        per_request.append(cached)
        cached_total += cached
        input_total += total_in
    return {"cached_tokens": per_request, "cost": round(cost, 6),
            "cached_share": round(cached_total / input_total, 3) if input_total else 0.0}
