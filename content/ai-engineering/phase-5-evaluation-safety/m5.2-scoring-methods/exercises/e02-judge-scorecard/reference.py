def scorecard(human, judge):
    if len(human) != len(judge) or not human:
        raise ValueError("label lists must be non-empty and the same length")
    pos = [j for h, j in zip(human, judge) if h == 1]
    neg = [j for h, j in zip(human, judge) if h == 0]
    if not pos or not neg:
        raise ValueError("need at least one human pass and one human fail")
    judged_pass = [h for h, j in zip(human, judge) if j == 1]
    correct = sum(h == j for h, j in zip(human, judge))
    return {
        "tpr": round(sum(pos) / len(pos), 3),
        "tnr": round(neg.count(0) / len(neg), 3),
        "precision": round(sum(judged_pass) / len(judged_pass), 3) if judged_pass else 0.0,
        "accuracy": round(correct / len(human), 3),
    }


def disagreements(ids, human, judge):
    return {
        "too_lenient": [i for i, h, j in zip(ids, human, judge) if h == 0 and j == 1],
        "too_strict": [i for i, h, j in zip(ids, human, judge) if h == 1 and j == 0],
    }


def corrected_rate(observed, tpr, tnr):
    if tpr + tnr <= 1:
        raise ValueError("judge is no better than chance")
    value = (observed + tnr - 1) / (tpr + tnr - 1)
    return round(min(1.0, max(0.0, value)), 3)


def trustworthy(card, min_rate=0.8):
    return card["tpr"] >= min_rate and card["tnr"] >= min_rate
