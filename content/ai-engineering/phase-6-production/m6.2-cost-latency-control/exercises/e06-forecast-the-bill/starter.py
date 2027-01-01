import math


def fit_line(values):
    raise NotImplementedError


def pearson(values):
    raise NotImplementedError


def forecast_month(daily_costs, days_in_month, budget):
    """The old forecast: today's average times the days in the month."""
    projected = sum(daily_costs) / len(daily_costs) * days_in_month
    return {"projected_total": round(projected, 2), "over_budget": projected > budget}
