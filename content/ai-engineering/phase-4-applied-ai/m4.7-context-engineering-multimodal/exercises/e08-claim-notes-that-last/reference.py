def update_notes(notes, facts, max_items):
    new = {k: dict(v) for k, v in notes.items()}
    for f in facts:
        pinned = f.get("pinned", False)
        old = new.get(f["key"])
        if old is None:
            new[f["key"]] = {"value": f["value"], "turn": f["turn"], "pinned": pinned}
            continue
        if f["turn"] >= old["turn"]:
            old["value"], old["turn"] = f["value"], f["turn"]
        old["pinned"] = old["pinned"] or pinned
    if sum(1 for v in new.values() if v["pinned"]) > max_items:
        raise ValueError("pinned notes do not fit")
    dropped = []
    while len(new) > max_items:
        key = min((k for k, v in new.items() if not v["pinned"]), key=lambda k: (new[k]["turn"], k))
        del new[key]
        dropped.append(key)
    return new, dropped


def render(notes):
    if not notes:
        return "Claim notes: none"
    lines = ["Claim notes:"]
    order = sorted(notes, key=lambda k: (not notes[k]["pinned"], k))
    for k in order:
        n = notes[k]
        lines.append(f"- {k}: {n['value']} (turn {n['turn']})" + (" [pinned]" if n["pinned"] else ""))
    return "\n".join(lines)
