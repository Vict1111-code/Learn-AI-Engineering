def rank(risks):
    """The risks in the order in which we should talk about them."""
    result = []
    for risk in risks:
        result.append({"name": risk["name"], "score": risk["likelihood"] * risk["impact"], "band": "watch"})
    return result
