def _check(*ps: float) -> None:
    for p in ps:
        if not 0.0 <= p <= 1.0:
            raise ValueError(f"probability out of range: {p}")


def posterior(prior: float, sensitivity: float, false_positive_rate: float) -> float:
    _check(prior, sensitivity, false_positive_rate)
    num = sensitivity * prior
    den = num + false_positive_rate * (1 - prior)
    return num / den if den else 0.0


def update_many(prior: float, results: list, sensitivity: float, false_positive_rate: float) -> float:
    p = prior
    for flagged in results:
        if flagged:
            p = posterior(p, sensitivity, false_positive_rate)
        else:
            p = posterior(p, 1 - sensitivity, 1 - false_positive_rate)
    return p
