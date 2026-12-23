def valid(number):
    return type(number) is int and 1 <= number <= 5


def band(score, impact):
    if score >= 15:
        return "now"
    if score >= 8 or impact == 5:
        return "plan"
    return "watch"


def rank(risks):
    """The risks in the order in which we should talk about them."""
    checked = []
    for risk in risks:
        name, likelihood, impact = risk.get("name"), risk.get("likelihood"), risk.get("impact")
        if not valid(likelihood) or not valid(impact):
            raise ValueError(f"{name}: likelihood and impact must be whole numbers from 1 to 5.")
        if not str(risk.get("why") or "").strip():
            raise ValueError(f"{name}: why these numbers? Write one reason.")
        checked.append((-likelihood * impact, -impact, name))
    return [{"name": name, "score": -score, "band": band(-score, -impact)} for score, impact, name in sorted(checked)]
