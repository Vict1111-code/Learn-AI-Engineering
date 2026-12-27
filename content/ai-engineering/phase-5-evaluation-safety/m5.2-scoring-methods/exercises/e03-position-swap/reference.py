def to_system(verdict, shown_first, shown_second):
    if verdict == "first":
        return shown_first
    if verdict == "second":
        return shown_second
    if verdict == "tie":
        return "tie"
    raise ValueError(f"unknown verdict: {verdict!r}")


def _both(record):
    return to_system(record["ab"], "A", "B"), to_system(record["ba"], "B", "A")


def final_verdict(record):
    first, second = _both(record)
    return first if first == second else "tie"


def consistency(records):
    return round(sum(a == b for a, b in map(_both, records)) / len(records), 3)


def _rate(verdicts, system):
    return round((verdicts.count(system) + 0.5 * verdicts.count("tie")) / len(verdicts), 3)


def win_rate(records, system):
    return _rate([final_verdict(r) for r in records], system)


def first_position_rate(records):
    votes = [v for r in records for v in (r["ab"], r["ba"]) if v != "tie"]
    if not votes:
        return 0.5
    return round(votes.count("first") / len(votes), 3)


def naive_win_rate(records, system):
    return _rate([to_system(r["ab"], "A", "B") for r in records], system)
