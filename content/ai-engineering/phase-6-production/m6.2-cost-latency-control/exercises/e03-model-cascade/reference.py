def run_cascade(cases, threshold, small_cost, large_cost):
    correct = escalated = 0
    cost = 0.0
    for c in cases:
        cost += small_cost
        if c["small_confidence"] < threshold:
            escalated += 1
            cost += large_cost
            correct += bool(c["large_correct"])
        else:
            correct += bool(c["small_correct"])
    return {"accuracy": round(correct / len(cases), 3), "cost": round(cost, 6), "escalated": escalated}


def large_only(cases, large_cost):
    correct = sum(bool(c["large_correct"]) for c in cases)
    return {"accuracy": round(correct / len(cases), 3), "cost": round(large_cost * len(cases), 6),
            "escalated": len(cases)}


def best_threshold(cases, thresholds, small_cost, large_cost, min_accuracy):
    best = None
    for t in sorted(thresholds):
        r = run_cascade(cases, t, small_cost, large_cost)
        if r["accuracy"] >= min_accuracy and (best is None or r["cost"] < best[1]):
            best = (t, r["cost"])
    return None if best is None else best[0]
