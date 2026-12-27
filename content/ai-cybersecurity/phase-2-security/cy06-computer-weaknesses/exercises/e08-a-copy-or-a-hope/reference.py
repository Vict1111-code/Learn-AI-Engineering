from datetime import datetime, timedelta


def age(moment, now):
    return now - datetime.fromisoformat(moment)


def check(needs, copies, now):
    """What is wrong with our copies: (name, problem)."""
    found = []
    for name, hours in needs.items():
        mine = [c for c in copies if c["of"] == name]
        good = [c for c in mine if timedelta(0) <= age(c["made"], now) <= timedelta(hours=hours)]
        if not good:
            found.append((name, "no good copy"))
            continue
        tested = any(c["restored"] and timedelta(0) <= age(c["restored"]["on"], now) <= timedelta(days=90) and c["restored"]["sha256"] == c["sha256"] for c in mine)
        problems = {
            "fewer than 3": 1 + len(good) < 3,
            "one kind of medium": len({c["medium"] for c in good}) == 1,
            "nothing outside": all(c["place"] == "clinic" for c in good),
            "always connected": all(c["connected"] for c in good),
            "never tested": not tested,
        }
        found += [(name, problem) for problem, there in problems.items() if there]
    return sorted(found)
