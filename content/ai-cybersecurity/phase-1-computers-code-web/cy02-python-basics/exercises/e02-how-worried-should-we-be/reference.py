def verdict(failed, got_in, limit=5):
    """How worried should we be about one address?"""
    if failed < 0:
        raise ValueError(f"failed cannot be negative: {failed}")
    if failed >= limit and got_in:
        return "ACT NOW"
    if failed >= limit:
        return "WATCH"
    return "ok"
