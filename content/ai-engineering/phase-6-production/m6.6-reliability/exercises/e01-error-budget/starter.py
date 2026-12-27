def sli(good, total):
    raise NotImplementedError


def allowed_bad(slo, total):
    raise NotImplementedError


def budget_left(slo, good, total):
    raise NotImplementedError


def burn_rate(slo, good, total):
    raise NotImplementedError


def hours_to_empty(slo, rate, period_days=30, spent=0.0):
    raise NotImplementedError


def downtime_minutes(slo, period_days=30):
    raise NotImplementedError
