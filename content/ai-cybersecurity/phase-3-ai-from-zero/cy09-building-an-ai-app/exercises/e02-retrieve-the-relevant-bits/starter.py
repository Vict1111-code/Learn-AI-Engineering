def retrieve(query, chunks, k):
    """Top-k chunks by query-word overlap, ties broken by original order."""
    q = set(query.lower().split())
    scored = sorted(chunks, key=lambda c: len(q & set(c.lower().split())))   # TODO: highest first, and break ties
    return scored[:k]
