import numpy as np


def cosine(a, b):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na == 0 or nb == 0:
        return 0.0
    return float(a @ b / (na * nb))


class SemanticCache:
    def __init__(self, threshold):
        self.threshold = threshold
        self.entries = []                   # (tenant, vector, answer)

    def add(self, tenant, vector, answer):
        self.entries.append((tenant, np.asarray(vector, dtype=float), answer))

    def lookup(self, tenant, vector):
        best, best_score = None, None
        for t, v, answer in self.entries:
            if t != tenant:
                continue
            score = cosine(v, vector)
            if score >= self.threshold and (best_score is None or score > best_score):
                best, best_score = answer, score
        return best


def evaluate(pairs, threshold):
    """pairs: (similarity, same_meaning) from a labelled sample of question pairs."""
    hits = [same for sim, same in pairs if sim >= threshold]
    wrong = sum(1 for same in hits if not same)
    return {"hits": len(hits), "wrong_hits": wrong,
            "hit_rate": round(len(hits) / len(pairs), 3) if pairs else 0.0,
            "wrong_hit_rate": round(wrong / len(hits), 3) if hits else 0.0}


def safest_threshold(pairs, thresholds, max_wrong=0.02):
    best = None
    for th in sorted(thresholds):
        r = evaluate(pairs, th)
        if r["hits"] and r["wrong_hit_rate"] <= max_wrong:
            if best is None or r["hit_rate"] > best[1]:
                best = (th, r["hit_rate"])
    return None if best is None else best[0]
