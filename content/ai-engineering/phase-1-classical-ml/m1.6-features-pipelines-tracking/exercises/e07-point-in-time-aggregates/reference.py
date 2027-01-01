def group_agg(values, groups):
    if len(values) != len(groups):
        raise ValueError("values and groups differ in length")
    seen = {}
    for v, g in zip(values, groups):
        seen.setdefault(g, []).append(float(v))
    return {g: {"min": min(vs), "max": max(vs), "mean": sum(vs) / len(vs), "count": len(vs)}
            for g, vs in sorted(seen.items())}


def customer_features(transactions, cutoff, window_days):
    if window_days <= 0:
        raise ValueError("window_days must be positive")
    past = {}
    for customer, day, amount in transactions:
        if day < cutoff:
            past.setdefault(customer, []).append((day, float(amount)))
    out = {}
    for customer in sorted(past):
        rows = past[customer]
        recent = [a for d, a in rows if d >= cutoff - window_days]
        out[customer] = {
            "count": len(recent),
            "total": sum(recent),
            "mean": sum(recent) / len(recent) if recent else 0.0,
            "max": max(recent) if recent else 0.0,
            "days_since_last": cutoff - max(d for d, _ in rows),
        }
    return out
