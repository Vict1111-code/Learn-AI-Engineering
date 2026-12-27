"""Your alert rules. evaluate(series) gets one {"good", "total"} per minute and returns the alerts it raised,
each as {"severity": "page" or "ticket", "start": minute, "end": minute}. This starting version never alerts."""
SLO = 0.995


def evaluate(series, slo=SLO):
    return []
