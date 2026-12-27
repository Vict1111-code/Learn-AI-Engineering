RULES = [
    ("page", 60, 5, 14.4),
    ("page", 360, 30, 6.0),
    ("ticket", 4320, 360, 1.0),
]


def burn(series, end, minutes, slo):
    raise NotImplementedError


def fires(series, minute, slo=0.995, rules=RULES):
    raise NotImplementedError


def alerts(series, slo=0.995, rules=RULES):
    raise NotImplementedError
