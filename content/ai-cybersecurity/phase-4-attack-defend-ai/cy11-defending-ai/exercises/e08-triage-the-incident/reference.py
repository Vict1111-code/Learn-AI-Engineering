def severity(impact, likelihood):
    """Severity tier from impact x likelihood (each 1-3)."""
    score = impact * likelihood
    if score >= 6:
        return "high"
    if score >= 3:
        return "medium"
    return "low"
