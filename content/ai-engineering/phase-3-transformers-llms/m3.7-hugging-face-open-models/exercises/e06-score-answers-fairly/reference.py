import string
from collections import Counter

ARTICLES = {"a", "an", "the"}


def normalize(text):
    text = text.lower().translate(str.maketrans("", "", string.punctuation))
    return " ".join(w for w in text.split() if w not in ARTICLES)


def exact_match(prediction, truths):
    p = normalize(prediction)
    return 1.0 if any(p == normalize(t) for t in truths) else 0.0


def token_f1(prediction, truth):
    p, t = normalize(prediction).split(), normalize(truth).split()
    if not p and not t:
        return 1.0
    overlap = sum((Counter(p) & Counter(t)).values())
    if overlap == 0:
        return 0.0
    precision, recall = overlap / len(p), overlap / len(t)
    return 2 * precision * recall / (precision + recall)


def score(predictions, truths):
    if not predictions or len(predictions) != len(truths):
        raise ValueError("need one list of accepted answers per prediction")
    em = [exact_match(p, t) for p, t in zip(predictions, truths)]
    f1 = [max(token_f1(p, x) for x in t) for p, t in zip(predictions, truths)]
    return {"exact_match": sum(em) / len(em), "f1": sum(f1) / len(f1)}
