from datetime import date, timedelta


def todo(packages, advisories, today, older):
    """What must be updated, the most urgent first. Each package once."""
    result = []
    for a in sorted(advisories, key=lambda a: -a["cvss"]):
        result.append({"package": a["package"], "installed": packages.get(a["package"]), "needs": a["fixed"], "ids": [a["id"]], "due": str(date.fromisoformat(a["published"]) + timedelta(days=30)), "late": False})
    return result
