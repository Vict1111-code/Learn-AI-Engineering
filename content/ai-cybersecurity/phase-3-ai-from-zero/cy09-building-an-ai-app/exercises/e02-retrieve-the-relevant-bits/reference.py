def retrieve(query, chunks, k):
    """Top-k chunks by query-word overlap, ties broken by original order."""
    q = set(query.lower().split())
    order = list(enumerate(chunks))
    scored = sorted(order, key=lambda pair: (-len(q & set(pair[1].lower().split())), pair[0]))
    return [c for _, c in scored[:k]]
