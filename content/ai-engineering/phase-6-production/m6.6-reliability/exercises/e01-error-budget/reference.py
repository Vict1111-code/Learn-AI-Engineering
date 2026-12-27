def sli(good, total):
    return round(good / total, 6) if total else 1.0


def allowed_bad(slo, total):
    return round((1 - slo) * total)


def budget_left(slo, good, total):
    if not total:
        return 1.0
    return round(1 - (total - good) / ((1 - slo) * total), 4)


def burn_rate(slo, good, total):
    if not total:
        return 0.0
    return round(((total - good) / total) / (1 - slo), 2)


def hours_to_empty(slo, rate, period_days=30, spent=0.0):
    if rate <= 0:
        return None
    return round(period_days * 24 * (1 - spent) / rate, 1)


def downtime_minutes(slo, period_days=30):
    return round((1 - slo) * period_days * 24 * 60, 1)
