def score(flags, labels):
    """Recall and precision of a detector over a labelled batch."""
    tp = sum(f and l for f, l in zip(flags, labels))
    fp = sum(f and not l for f, l in zip(flags, labels))
    fn = sum((not f) and l for f, l in zip(flags, labels))
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    return {"recall": recall, "precision": precision}
