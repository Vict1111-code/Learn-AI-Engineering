def slice_report(results, keys, min_size=5):
    groups = {("all", "all"): [r["passed"] for r in results]}
    for k in keys:
        for r in results:
            groups.setdefault((k, r.get(k)), []).append(r["passed"])
    return {g: {"n": len(v), "pass_rate": round(sum(v) / len(v), 4), "small": len(v) < min_size}
            for g, v in groups.items()}


def flag_slices(report, targets, default=0.85):
    out = []
    for (k, v), s in report.items():
        if (k, v) == ("all", "all") or s["small"]:
            continue
        target = targets.get((k, v), targets.get(k, default))
        if s["pass_rate"] < target:
            out.append((k, v))
    return sorted(out, key=lambda kv: (report[kv]["pass_rate"], str(kv[0]), str(kv[1])))


def worst_cases(results, key, value, limit=3):
    return [r for r in results if r.get(key) == value and not r["passed"]][:limit]
