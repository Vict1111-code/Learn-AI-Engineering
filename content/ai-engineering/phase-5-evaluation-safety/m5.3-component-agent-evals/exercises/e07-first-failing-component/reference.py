STAGES = ("route", "retrieve", "generate", "check")


def first_failure(record, stages=STAGES):
    checks = record["checks"]
    for s in stages:
        if s not in checks:
            raise ValueError(f"{record.get('id')}: no result for {s}")
        if not checks[s]:
            return s
    return None


def attribute(records, stages=STAGES):
    out = {s: 0 for s in stages}
    out["passed"] = 0
    for r in records:
        s = first_failure(r, stages)
        out[s if s else "passed"] += 1
    return out


def blame_share(records, stages=STAGES):
    counts = attribute(records, stages)
    failed = len(records) - counts["passed"]
    return {s: round(counts[s] / failed, 4) if failed else 0.0 for s in stages}


def masked(records, stages=STAGES):
    out = []
    for r in records:
        first = first_failure(r, stages)
        if first is None:
            continue
        later = [s for s in stages[stages.index(first) + 1:] if not r["checks"][s]]
        if later:
            out.append((r["id"], first, later))
    return out
