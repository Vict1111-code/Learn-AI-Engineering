def page(messages, tenant, conversation, limit=10, before=None):
    """One page of a conversation, newest page first, items oldest first inside the page."""
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 50:
        raise ValueError("limit must be a whole number from 1 to 50")
    mine = [m for m in messages if m["tenant"] == tenant and m["conversation"] == conversation
            and (before is None or m["seq"] < before)]
    mine.sort(key=lambda m: m["seq"])
    items = mine[-limit:]
    older = len(mine) > len(items)
    return {"items": items, "next_before": items[0]["seq"] if older else None}


def walk(messages, tenant, conversation, limit=10):
    """Every page from the newest back to the oldest, as lists of seq numbers."""
    pages, before = [], None
    while True:
        p = page(messages, tenant, conversation, limit, before)
        if p["items"]:
            pages.append([m["seq"] for m in p["items"]])
        if p["next_before"] is None:
            return pages
        before = p["next_before"]
