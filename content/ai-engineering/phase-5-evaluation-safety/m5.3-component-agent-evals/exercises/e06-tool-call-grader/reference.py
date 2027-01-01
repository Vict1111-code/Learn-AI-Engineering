TYPES = {"str": str, "int": int, "float": (int, float), "bool": bool}


def _type_ok(value, name):
    if name in ("int", "float") and isinstance(value, bool):
        return False
    return isinstance(value, TYPES[name])


def valid_args(call, schema):
    tool = call["tool"]
    if tool not in schema:
        return [f"unknown tool {tool}"]
    spec = schema[tool]
    required, optional = spec.get("required", {}), spec.get("optional", {})
    args = call.get("args", {})
    problems = []
    for name in required:
        if name not in args:
            problems.append(f"missing {name}")
    for name, value in args.items():
        kind = required.get(name) or optional.get(name)
        if kind is None:
            problems.append(f"unexpected {name}")
        elif not _type_ok(value, kind):
            problems.append(f"{name} should be {kind}")
    return sorted(problems)


def _same(a, b, loose):
    if a.keys() != b.keys():
        return False
    for k in a:
        x, y = a[k], b[k]
        if k in loose and isinstance(x, str) and isinstance(y, str):
            x, y = x.strip().casefold(), y.strip().casefold()
        if x != y:
            return False
    return True


def grade_step(expected, actual, schema, loose=()):
    if expected is None:
        return "abstained correctly" if actual is None else "should have abstained"
    if actual is None:
        return "missed call"
    if actual["tool"] != expected["tool"]:
        return "wrong tool"
    if valid_args(actual, schema):
        return "invalid args"
    if not _same(expected.get("args", {}), actual.get("args", {}), loose):
        return "wrong args"
    return "correct"


def summary(grades):
    out = {}
    for g in grades:
        out[g] = out.get(g, 0) + 1
    good = out.get("correct", 0) + out.get("abstained correctly", 0)
    out["accuracy"] = round(good / len(grades), 4) if grades else 0.0
    return out
