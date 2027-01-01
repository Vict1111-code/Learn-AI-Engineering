def group_agg(values, groups):
    raise NotImplementedError


def customer_features(transactions, cutoff, window_days):
    out = {}
    for customer, day, amount in transactions:             # placeholder: uses every row, future included
        f = out.setdefault(customer, {"count": 0, "total": 0.0, "mean": 0.0, "max": 0.0, "days_since_last": 0})
        f["count"] += 1
        f["total"] += amount
        f["max"] = max(f["max"], amount)
        f["mean"] = f["total"] / f["count"]
    return out
