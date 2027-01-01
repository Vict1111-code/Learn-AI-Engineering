def f1_from(precision, recall):
    raise NotImplementedError


def metrics(tp, fp, fn, tn):
    raise NotImplementedError


def mismatches(reported, tp, fp, fn, tn, decimals=1):
    raise NotImplementedError


def micro_and_macro_f1(per_class):
    """(micro F1, macro F1) from a list of (tp, fp, fn) per class."""
    raise NotImplementedError
