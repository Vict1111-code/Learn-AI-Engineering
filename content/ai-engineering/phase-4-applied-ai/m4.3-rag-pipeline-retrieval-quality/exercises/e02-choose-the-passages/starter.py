def rerank(query, candidates, scorer):
    raise NotImplementedError


def mmr_select(scored, similarity, k, lam):
    raise NotImplementedError


def select_passages(query, candidates, scorer, similarity, budget, min_score, k=8, lam=0.7):
    raise NotImplementedError
