import math
from collections import Counter


def agreement(records):
    if not records:
        return 1.0
    return round(sum(r["live"] == r["shadow"] for r in records) / len(records), 4)


def disagreements(records, top=3):
    counts = Counter((r["live"], r["shadow"]) for r in records if r["live"] != r["shadow"])
    ordered = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0][0], kv[0][1]))
    return [(live, shadow, n) for (live, shadow), n in ordered[:top]]


def accuracy(records, which):
    labelled = [r for r in records if r["truth"] is not None]
    if not labelled:
        return None
    return round(sum(r[which] == r["truth"] for r in labelled) / len(labelled), 4)


def p95(values):
    if not values:
        return None
    ordered = sorted(values)
    return ordered[math.ceil(0.95 * len(ordered)) - 1]


def shadow_report(records, min_labelled=50, max_latency_ratio=1.2):
    labelled = sum(r["truth"] is not None for r in records)
    report = {
        "agreement": agreement(records),
        "live_accuracy": accuracy(records, "live"),
        "shadow_accuracy": accuracy(records, "shadow"),
        "live_p95": p95([r["live_ms"] for r in records]),
        "shadow_p95": p95([r["shadow_ms"] for r in records]),
        "labelled": labelled,
    }
    if labelled < min_labelled:
        report["decision"] = "wait for labels"
    elif report["shadow_p95"] > max_latency_ratio * report["live_p95"]:
        report["decision"] = "too slow"
    elif report["shadow_accuracy"] >= report["live_accuracy"]:
        report["decision"] = "ready for canary"
    else:
        report["decision"] = "not better"
    return report
