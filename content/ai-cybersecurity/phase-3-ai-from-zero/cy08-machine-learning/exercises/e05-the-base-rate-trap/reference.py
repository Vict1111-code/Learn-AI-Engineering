def expected(n, prevalence, recall, fpr):
    """Expected tp, fp and precision at a given base rate."""
    positives = n * prevalence
    negatives = n * (1 - prevalence)
    tp = positives * recall
    fp = negatives * fpr
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    return {"tp": tp, "fp": fp, "precision": precision}
