def bill(calls, ttl=300, write=1.25, read=0.1, min_tokens=1024):
    last_used, out, hits = {}, [], 0
    for c in calls:
        p, tail, name = c["prefix_tokens"], c["tail_tokens"], c["prefix"]
        if name in last_used and c["t"] - last_used[name] <= ttl:
            cost, hit = p * read + tail, True
            last_used[name] = c["t"]
            hits += 1
        elif p >= min_tokens:
            cost, hit = p * write + tail, False
            last_used[name] = c["t"]
        else:
            cost, hit = p + tail, False
        out.append({"hit": hit, "cost": round(cost, 2)})
    total = round(sum(x["cost"] for x in out), 2)
    rate = round(hits / len(calls), 3) if calls else 0.0
    return {"calls": out, "total": total, "hit_rate": rate}


def baseline(calls):
    return float(sum(c["prefix_tokens"] + c["tail_tokens"] for c in calls))


def cheapest(calls, options, min_tokens=1024):
    best = None
    for name, (ttl, write) in options.items():
        total = bill(calls, ttl=ttl, write=write, read=0.1, min_tokens=min_tokens)["total"]
        if best is None or total < best[1]:
            best = (name, total)
    return best
