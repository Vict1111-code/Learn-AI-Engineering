def severity(impact, likelihood):
    """Severity tier from impact x likelihood (each 1-3)."""
    if impact >= 3:
        return "high"
    if impact >= 2:
        return "medium"
    return "low"            # TODO: use impact * likelihood, not impact alone
