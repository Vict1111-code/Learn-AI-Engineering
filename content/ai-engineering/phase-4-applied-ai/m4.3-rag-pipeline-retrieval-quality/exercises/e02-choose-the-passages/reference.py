def rerank(query, candidates, scorer):
    scored = [(c, scorer(query, c["text"])) for c in candidates]
    scored.sort(key=lambda p: (-p[1], p[0]["id"]))
    return scored


def mmr_select(scored, similarity, k, lam):
    chosen, left = [], list(scored)
    while left and len(chosen) < k:
        def value(pair):
            penalty = max((similarity(pair[0], c) for c, _ in chosen), default=0.0)
            return lam * pair[1] - (1 - lam) * penalty
        best = min(left, key=lambda p: (-value(p), p[0]["id"]))
        chosen.append(best)
        left.remove(best)
    return chosen


def select_passages(query, candidates, scorer, similarity, budget, min_score, k=8, lam=0.7):
    scored = rerank(query, candidates, scorer)
    if not scored or scored[0][1] < min_score:
        return []
    scored = [p for p in scored if p[1] >= min_score]
    kept, left = [], budget
    for cand, _ in mmr_select(scored, similarity, k, lam):
        if cand["tokens"] <= left:
            kept.append(cand["id"])
            left -= cand["tokens"]
    return kept
