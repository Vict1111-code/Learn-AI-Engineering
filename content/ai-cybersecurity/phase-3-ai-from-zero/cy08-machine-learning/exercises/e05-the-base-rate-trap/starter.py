def expected(n, prevalence, recall, fpr):
    """Expected tp, fp and precision at a given base rate."""
    positives = n * 0.5                 # TODO: use the real prevalence, not 50/50
    negatives = n * 0.5
    tp = positives * recall
    fp = negatives * fpr
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    return {"tp": tp, "fp": fp, "precision": precision}
