"""A small multinomial Naive Bayes classifier for ticket routing. Standard library only.

The model is a plain dict, so it can be saved as JSON and loaded again exactly.
"""
import math
from collections import Counter


def tokens(text):
    return text.lower().split()


def train(rows, alpha=1.0):
    """rows: dicts with "text" and "team". Returns a JSON-serialisable model."""
    teams = sorted({r["team"] for r in rows})
    counts = {t: Counter() for t in teams}
    docs = Counter(r["team"] for r in rows)
    for r in rows:
        counts[r["team"]].update(tokens(r["text"]))
    vocab = sorted(set().union(*counts.values()))
    return {
        "teams": teams, "alpha": alpha, "vocab": vocab,
        "prior": {t: docs[t] / len(rows) for t in teams},
        "counts": {t: dict(counts[t]) for t in teams},
        "totals": {t: sum(counts[t].values()) for t in teams},
    }


def predict(model, text):
    v = len(model["vocab"])
    best, best_score = None, -math.inf
    for t in model["teams"]:
        score = math.log(model["prior"][t])
        for w in tokens(text):
            score += math.log((model["counts"][t].get(w, 0) + model["alpha"]) / (model["totals"][t] + model["alpha"] * v))
        if score > best_score:
            best, best_score = t, score
    return best


def accuracy(model, rows):
    return round(sum(predict(model, r["text"]) == r["team"] for r in rows) / len(rows), 4) if rows else 0.0


def macro_f1(model, rows):
    preds = [predict(model, r["text"]) for r in rows]
    f1s = []
    for t in sorted({r["team"] for r in rows}):
        tp = sum(p == t and r["team"] == t for p, r in zip(preds, rows))
        fp = sum(p == t and r["team"] != t for p, r in zip(preds, rows))
        fn = sum(p != t and r["team"] == t for p, r in zip(preds, rows))
        f1s.append(2 * tp / (2 * tp + fp + fn) if tp else 0.0)
    return round(sum(f1s) / len(f1s), 4) if f1s else 0.0
