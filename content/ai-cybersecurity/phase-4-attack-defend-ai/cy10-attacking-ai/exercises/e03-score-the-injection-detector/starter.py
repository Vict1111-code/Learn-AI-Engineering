def score(flags, labels):
    """Recall and precision of a detector over a labelled batch."""
    correct = sum(f == l for f, l in zip(flags, labels))
    acc = correct / len(labels) if labels else 0.0
    return {"recall": acc, "precision": acc}       # TODO: recall and precision, not accuracy
