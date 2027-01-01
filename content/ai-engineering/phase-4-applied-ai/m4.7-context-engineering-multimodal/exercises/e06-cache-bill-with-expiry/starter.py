def bill(calls, ttl=300, write=1.25, read=0.1, min_tokens=1024):
    # Treats every call after the first as a hit, with no expiry.
    out, seen = [], set()
    for c in calls:
        hit = c["prefix"] in seen
        seen.add(c["prefix"])
        cost = c["prefix_tokens"] * (read if hit else write) + c["tail_tokens"]
        out.append({"hit": hit, "cost": round(cost, 2)})
    total = round(sum(x["cost"] for x in out), 2)
    return {"calls": out, "total": total, "hit_rate": 0.0}


def baseline(calls):
    raise NotImplementedError


def cheapest(calls, options, min_tokens=1024):
    raise NotImplementedError
