from datetime import date, timedelta


def days(advisory):
    """How long may we wait? The rule of the house."""
    if advisory["known_exploited"]:
        return 2
    if advisory["cvss"] >= 7:
        return 7 if advisory["epss"] >= 0.1 else 30
    return 90


def todo(packages, advisories, today, older):
    """What must be updated, the most urgent first. Each package once."""
    found = {}
    for a in advisories:
        name = a["package"]
        if name not in packages or not older(packages[name], a["fixed"]):
            continue
        due = (date.fromisoformat(a["published"]) + timedelta(days=days(a))).isoformat()
        entry = found.setdefault(name, {"package": name, "installed": packages[name], "needs": a["fixed"], "ids": [], "due": due})
        entry["ids"].append(a["id"])
        entry["due"] = min(entry["due"], due)
        if older(entry["needs"], a["fixed"]):
            entry["needs"] = a["fixed"]
    for entry in found.values():
        entry["ids"].sort()
        entry["late"] = entry["due"] < today.isoformat()
    return sorted(found.values(), key=lambda e: (e["due"], e["package"]))
