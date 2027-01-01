def update_notes(notes, facts, max_items):
    # The newest fact always wins and nothing is ever dropped.
    new = dict(notes)
    for f in facts:
        new[f["key"]] = {"value": f["value"], "turn": f["turn"], "pinned": f.get("pinned", False)}
    return new, []


def render(notes):
    raise NotImplementedError
