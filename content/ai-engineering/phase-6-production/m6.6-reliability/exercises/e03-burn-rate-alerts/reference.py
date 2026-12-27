RULES = [
    ("page", 60, 5, 14.4),
    ("page", 360, 30, 6.0),
    ("ticket", 4320, 360, 1.0),
]


def burn(series, end, minutes, slo):
    window = series[max(0, end + 1 - minutes):end + 1]
    total = sum(m["total"] for m in window)
    if not total:
        return 0.0
    bad = sum(m["total"] - m["good"] for m in window)
    return round(bad / total / (1 - slo), 2)


def fires(series, minute, slo=0.995, rules=RULES):
    hit = {sev for sev, long_, short, rate in rules
           if burn(series, minute, long_, slo) >= rate and burn(series, minute, short, slo) >= rate}
    for sev in ("page", "ticket"):
        if sev in hit:
            return sev
    return None


def alerts(series, slo=0.995, rules=RULES):
    out = []
    for minute in range(len(series)):
        sev = fires(series, minute, slo, rules)
        if sev and out and out[-1]["severity"] == sev and out[-1]["end"] == minute - 1:
            out[-1]["end"] = minute
        elif sev:
            out.append({"severity": sev, "start": minute, "end": minute})
    return out
