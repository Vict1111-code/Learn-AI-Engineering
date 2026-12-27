class BudgetError(Exception):
    pass


def build_context(parts, budget, reserve):
    space = budget - reserve
    must = [p for p in parts if p["priority"] == 0]
    used = sum(p["tokens"] for p in must)
    if used > space:
        raise BudgetError("required parts do not fit: " + ", ".join(p["name"] for p in must))
    size = {p["name"]: p["tokens"] for p in must}
    shrunk = set()

    units, seen_groups = [], set()
    for i, p in enumerate(parts):
        if p["priority"] == 0:
            continue
        g = p.get("group")
        if g is None:
            units.append((p["priority"], i, [p]))
        elif g not in seen_groups:
            seen_groups.add(g)
            members = [q for q in parts if q.get("group") == g and q["priority"] != 0]
            units.append((p["priority"], i, members))
    units.sort(key=lambda u: (u[0], u[1]))

    for _, _, members in units:
        total = sum(m["tokens"] for m in members)
        if used + total <= space:
            for m in members:
                size[m["name"]] = m["tokens"]
            used += total
        elif len(members) == 1 and members[0].get("group") is None and members[0].get("shrink_to") is not None \
                and used + members[0]["shrink_to"] <= space:
            m = members[0]
            size[m["name"]] = m["shrink_to"]
            shrunk.add(m["name"])
            used += m["shrink_to"]

    order = [p["name"] for p in parts if p["stable"] and p["name"] in size] + \
            [p["name"] for p in parts if not p["stable"] and p["name"] in size]
    return {"order": order, "used": used,
            "dropped": [p["name"] for p in parts if p["name"] not in size],
            "shrunk": [p["name"] for p in parts if p["name"] in shrunk]}
