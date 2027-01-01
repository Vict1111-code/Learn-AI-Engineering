def confusion_matrix(y_true, y_pred, labels):
    """Rows are true labels, columns are predicted labels, in the order of `labels`."""
    raise NotImplementedError


def per_class(y_true, y_pred, labels):
    """Per label: precision, recall, f1 (rounded to 4 places) and support."""
    raise NotImplementedError


def macro_f1(y_true, y_pred, labels):
    """The mean of the per-class F1 scores, rounded to 4 places."""
    raise NotImplementedError


def top_confusions(y_true, y_pred, n=3):
    """The n most frequent (true, predicted) mistakes with their counts."""
    raise NotImplementedError
