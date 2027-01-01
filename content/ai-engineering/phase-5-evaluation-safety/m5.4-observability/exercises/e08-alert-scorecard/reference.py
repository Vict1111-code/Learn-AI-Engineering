def incident_hours(incidents):
    hours = set()
    for start, end in incidents:
        if end < start:
            raise ValueError("an incident ends before it starts")
        hours.update(range(start, end + 1))
    return hours


def hour_confusion(hours, alerts, incidents):
    bad = incident_hours(incidents)
    alerts = set(alerts)
    c = {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
    for h in hours:
        if h in alerts:
            c["tp" if h in bad else "fp"] += 1
        else:
            c["fn" if h in bad else "tn"] += 1
    return c


def scorecard(hours, alerts, incidents):
    c = hour_confusion(hours, alerts, incidents)
    n = len(hours)
    if n == 0:
        raise ValueError("no hours")
    p = c["tp"] / (c["tp"] + c["fp"]) if c["tp"] + c["fp"] else 0.0
    r = c["tp"] / (c["tp"] + c["fn"]) if c["tp"] + c["fn"] else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return {
        "precision": round(p, 4),
        "recall": round(r, 4),
        "f1": round(f, 4),
        "accuracy": round((c["tp"] + c["tn"]) / n, 4),
        "always_quiet_accuracy": round((c["fp"] + c["tn"]) / n, 4),
    }


def detection_delays(incidents, alerts):
    alerts = sorted(set(alerts))
    out = []
    for start, end in incidents:
        hit = next((a for a in alerts if start <= a <= end), None)
        out.append(None if hit is None else hit - start)
    return out
