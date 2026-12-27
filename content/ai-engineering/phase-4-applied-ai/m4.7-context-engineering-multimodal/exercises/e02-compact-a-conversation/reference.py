def _attempt(history, keep_last, summarise):
    start = max(0, len(history) - keep_last)
    while 0 < start < len(history) and history[start]["role"] == "tool":
        start -= 1
    before, window = history[:start], history[start:]
    pinned = [t for t in before if t.get("pinned")]
    old = [t for t in before if not t.get("pinned")]
    new = []
    if old:
        new.append({"role": "summary", "text": summarise(old)})
    return new + pinned + window, len(old)


def compact(history, budget, keep_last, summarise, count):
    if sum(count(t) for t in history) <= budget:
        return {"history": list(history), "summarised": 0}
    for k in range(keep_last, 0, -1):
        new, n = _attempt(history, k, summarise)
        if sum(count(t) for t in new) <= budget:
            return {"history": new, "summarised": n}
    raise ValueError("even the smallest window does not fit the budget")
