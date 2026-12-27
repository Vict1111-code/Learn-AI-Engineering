def _by_id(spans):
    return {s["span_id"]: s for s in spans}


def _dur(s):
    return s["end_ms"] - s["start_ms"]


def _root(spans):
    return next(s for s in spans if s["parent_id"] is None)


def children(spans):
    kids = {s["span_id"]: [] for s in spans}
    for s in sorted(spans, key=lambda s: s["start_ms"]):
        if s["parent_id"] is not None:
            kids[s["parent_id"]].append(s["span_id"])
    return kids


def render(spans):
    by_id, kids, lines = _by_id(spans), children(spans), []

    def walk(sid, depth):
        s = by_id[sid]
        lines.append(f"{'  ' * depth}{s['name']} {_dur(s)}ms")
        for k in kids[sid]:
            walk(k, depth + 1)

    walk(_root(spans)["span_id"], 0)
    return lines


def self_time(spans, span_id):
    by_id, kids = _by_id(spans), children(spans)
    return max(0, _dur(by_id[span_id]) - sum(_dur(by_id[k]) for k in kids[span_id]))


def critical_path(spans):
    by_id, kids = _by_id(spans), children(spans)
    sid, path = _root(spans)["span_id"], []
    while True:
        path.append(by_id[sid]["name"])
        if not kids[sid]:
            return path
        best = kids[sid][0]
        for k in kids[sid][1:]:
            if _dur(by_id[k]) > _dur(by_id[best]):
                best = k
        sid = best


def summary(spans):
    llm = [s for s in spans if s["kind"] == "llm"]
    return {
        "duration_ms": _dur(_root(spans)),
        "llm_calls": len(llm),
        "tool_calls": sum(s["kind"] == "tool" for s in spans),
        "tokens": sum(s["attrs"]["input_tokens"] + s["attrs"]["output_tokens"] for s in llm),
        "cost_usd": round(sum(s["attrs"]["cost_usd"] for s in llm), 6),
    }
