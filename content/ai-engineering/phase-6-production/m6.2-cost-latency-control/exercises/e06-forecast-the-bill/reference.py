import math


def fit_line(values):
    """Least-squares line through (0, v0), (1, v1), ...: returns (slope, intercept)."""
    n = len(values)
    if n < 2:
        raise ValueError("need at least two days")
    mx = (n - 1) / 2
    my = sum(values) / n
    sxx = sum((x - mx) ** 2 for x in range(n))
    sxy = sum((x - mx) * (y - my) for x, y in enumerate(values))
    slope = sxy / sxx
    return slope, my - slope * mx


def pearson(values):
    n = len(values)
    if n < 2:
        raise ValueError("need at least two days")
    mx, my = (n - 1) / 2, sum(values) / n
    sxx = sum((x - mx) ** 2 for x in range(n))
    syy = sum((y - my) ** 2 for y in values)
    if syy == 0:
        return 0.0
    sxy = sum((x - mx) * (y - my) for x, y in enumerate(values))
    return sxy / math.sqrt(sxx * syy)


def forecast_month(daily_costs, days_in_month, budget):
    n = len(daily_costs)
    if n > days_in_month:
        raise ValueError("more days than the month has")
    slope, intercept = fit_line(daily_costs)
    ahead = sum(max(0.0, slope * x + intercept) for x in range(n, days_in_month))
    projected = sum(daily_costs) + ahead
    return {"slope": round(slope, 4), "intercept": round(intercept, 4), "r": round(pearson(daily_costs), 4),
            "projected_total": round(projected, 2), "over_budget": projected > budget}
