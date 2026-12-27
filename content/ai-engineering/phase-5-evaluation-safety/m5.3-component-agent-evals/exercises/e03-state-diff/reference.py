from collections import Counter


def diff(before, after):
    changes = []
    for rid in sorted(set(before) | set(after)):
        if rid not in before:
            changes.append(("added", rid))
        elif rid not in after:
            changes.append(("removed", rid))
        else:
            for field in sorted(set(before[rid]) | set(after[rid])):
                old, new = before[rid].get(field), after[rid].get(field)
                if old != new:
                    changes.append(("changed", rid, field, old, new))
    return changes


def touched(changes):
    return {c[1] for c in changes}


def unexpected(changes, allowed):
    return [c for c in changes if c[1] not in allowed]


def expected_change_made(changes, record_id, field, new):
    return any(c[0] == "changed" and c[1:3] == (record_id, field) and c[4] == new for c in changes)


def clashes(state):
    count = Counter((r["day"], r["start"]) for r in state.values() if r.get("status") == "booked")
    return sorted(k for k, n in count.items() if n > 1)
