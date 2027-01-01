def confusion_at(scores, labels, threshold):
    """tp, fp, fn, tn when every score >= threshold is flagged as an injection."""
    raise NotImplementedError


def report(scores, labels, threshold):
    """precision, recall, fpr, accuracy and the accuracy of never flagging, rounded to 4 places."""
    raise NotImplementedError


def roc_auc(scores, labels):
    """The chance that an injection scores above a benign ticket, ties half."""
    raise NotImplementedError


def threshold_for_fpr(scores, labels, max_fpr):
    """(the lowest threshold whose false positive rate is at most max_fpr, recall there)."""
    raise NotImplementedError
