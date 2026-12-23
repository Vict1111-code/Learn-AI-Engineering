import math
from statistics import median


def _missing(v):
    return v is None or (isinstance(v, float) and math.isnan(v))


def _type_ok(v, wanted):
    wanted = wanted if isinstance(wanted, tuple) else (wanted,)
    if isinstance(v, bool):
        return bool in wanted
    return isinstance(v, wanted)


def _problem(v, rule):
    if _missing(v):
        return "missing" if rule.get("required", True) else None
    if "type" in rule and not _type_ok(v, rule["type"]):
        return "type"
    if ("min" in rule and v < rule["min"]) or ("max" in rule and v > rule["max"]):
        return "range"
    if "allowed" in rule and v not in rule["allowed"]:
        return "allowed"
    return None


def check_rows(rows, rules):
    return [(i, col, p) for i, row in enumerate(rows) for col, rule in rules.items() if (p := _problem(row.get(col), rule))]


def duplicates_across(train, test, keys):
    norm = lambda v: v.strip().lower() if isinstance(v, str) else v
    key = lambda row: tuple(norm(row[k]) for k in keys)
    seen = {key(r) for r in train}
    return [i for i, r in enumerate(test) if key(r) in seen]


def median_shift(old, new, max_ratio=2.0):
    if not old or not new:
        raise ValueError("Both lists need values.")
    a, b = median(old), median(new)
    if a <= 0 or b <= 0:
        raise ValueError("Medians must be positive to compare as a ratio.")
    return max(a / b, b / a) > max_ratio
