def page(messages, tenant, conversation, limit=10, before=None):
    """Return {"items": [...], "next_before": seq or None}. See README."""
    # A first try with an offset: it repeats messages when a new one arrives.
    mine = [m for m in messages if m["conversation"] == conversation]
    return {"items": mine[:limit], "next_before": None}


def walk(messages, tenant, conversation, limit=10):
    raise NotImplementedError
