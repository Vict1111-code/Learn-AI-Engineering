def stable_first(blocks, is_volatile):
    raise NotImplementedError


def simulate(requests, prices, ttl=300):
    """No caching at all: every input token at the full price."""
    cost = 0.0
    for r in requests:
        cost += (sum(t for _, t in r["blocks"]) * prices["input"] + r["output_tokens"] * prices["output"]) / 1e6
    return {"cached_tokens": [0] * len(requests), "cost": round(cost, 6), "cached_share": 0.0}
