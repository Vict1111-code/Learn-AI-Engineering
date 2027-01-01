import re


def loose_checker(text, truth):
    """Given. A hurried checker: 1 if the number appears anywhere inside a \\boxed{...}."""
    boxes = re.findall(r"\\boxed\{([^}]*)\}", text)
    return int(any(re.search(rf"(?<![\d.]){re.escape(str(truth))}(?![\d.])", b) for b in boxes))


def confusion(checker, human):
    if not checker or len(checker) != len(human):
        raise ValueError("the two lists must be non-empty and of the same length")
    counts = {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
    for c, h in zip(checker, human):
        counts[("t" if c == h else "f") + ("p" if c else "n")] += 1
    return counts


def _share(a, b):
    return a / b if b else 0.0


def precision_recall_f1(counts):
    precision = _share(counts["tp"], counts["tp"] + counts["fp"])
    recall = _share(counts["tp"], counts["tp"] + counts["fn"])
    return precision, recall, _share(2 * precision * recall, precision + recall)


def holes(answers, checker, human):
    return [a for a, c, h in zip(answers, checker, human) if c and not h]


def undeserved_share(counts):
    return _share(counts["fp"], counts["tp"] + counts["fp"])
