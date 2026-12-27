"""Multiwindow, multi-burn-rate alerts on the availability SLO (Google SRE Workbook, chapter 5)."""
SLO = 0.995
# severity, long window and short window in minutes, burn rate that both must reach
RULES = [
    ("page", 60, 5, 14.4),       # 2% of a 30-day budget in an hour
    ("page", 360, 30, 6.0),      # 5% of the budget in six hours
    ("ticket", 4320, 360, 1.0),  # 10% of the budget in three days
]


def evaluate(series, slo=SLO):
    """series: one {"good", "total"} per minute. Returns alerts as {"severity", "start", "end"} (minute numbers)."""
    bad_sum, total_sum = [0], [0]
    for m in series:
        bad_sum.append(bad_sum[-1] + m["total"] - m["good"])
        total_sum.append(total_sum[-1] + m["total"])

    def burn(end, minutes):
        lo = max(0, end + 1 - minutes)
        total = total_sum[end + 1] - total_sum[lo]
        return (bad_sum[end + 1] - bad_sum[lo]) / total / (1 - slo) if total else 0.0

    alerts, open_ = [], {}
    for minute in range(len(series)):
        firing = {sev for sev, long_, short, rate in RULES if burn(minute, long_) >= rate and burn(minute, short) >= rate}
        for sev in ("page", "ticket"):
            if sev in firing and sev not in open_:
                open_[sev] = {"severity": sev, "start": minute, "end": minute}
                alerts.append(open_[sev])
            elif sev in firing:
                open_[sev]["end"] = minute
            else:
                open_.pop(sev, None)
    return alerts
