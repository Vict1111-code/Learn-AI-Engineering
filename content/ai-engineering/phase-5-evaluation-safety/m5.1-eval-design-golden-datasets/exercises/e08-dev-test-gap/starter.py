def confusion(y_true, y_pred):
    """Counts of tp, fp, fn and tn, with 1 as the positive class."""
    raise NotImplementedError


def binary_metrics(y_true, y_pred):
    """accuracy, precision, recall and f1, each rounded to 4 places."""
    raise NotImplementedError


def gap_report(dev, test, max_gap=0.05):
    """Per metric: dev, test, gap and whether the gap is suspicious."""
    raise NotImplementedError
