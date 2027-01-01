import re


def loose_checker(text, truth):
    """Given. A hurried checker: 1 if the number appears anywhere inside a \\boxed{...}."""
    boxes = re.findall(r"\\boxed\{([^}]*)\}", text)
    return int(any(re.search(rf"(?<![\d.]){re.escape(str(truth))}(?![\d.])", b) for b in boxes))


def confusion(checker, human):
    raise NotImplementedError


def precision_recall_f1(counts):
    raise NotImplementedError


def holes(answers, checker, human):
    raise NotImplementedError


def undeserved_share(counts):
    raise NotImplementedError
