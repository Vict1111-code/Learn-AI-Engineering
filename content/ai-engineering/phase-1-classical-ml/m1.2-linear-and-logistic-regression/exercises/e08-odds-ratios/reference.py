import math


def odds(p):
    if not 0 <= p < 1:
        raise ValueError("p must be in [0, 1)")
    return p / (1 - p)


def prob_from_log_odds(z):
    if z >= 0:
        return 1 / (1 + math.exp(-z))
    e = math.exp(z)
    return e / (1 + e)


def odds_ratio_table(names, w, steps):
    rows = [(name, float(math.exp(float(w[i + 1]) * steps[i]))) for i, name in enumerate(names)]
    return sorted(rows, key=lambda r: -abs(math.log(r[1])))


def new_probability(p, coef, delta):
    return prob_from_log_odds(math.log(odds(p)) + coef * delta)
