import json
from string import Template


def render(template, **values):
    return Template(template).substitute(**values)


def _json(reply):
    try:
        data = json.loads(reply)
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def check(assertion, reply):
    kind = assertion.get("type")
    if kind == "json_valid":
        ok = _json(reply) is not None
        return ok, "" if ok else "reply is not a JSON object"
    if kind == "json_field":
        data, field, want = _json(reply), assertion["field"], assertion["equals"]
        if data is None:
            return False, "reply is not a JSON object"
        got = data.get(field)
        return (True, "") if got == want else (False, f"{field} is {got!r}, expected {want!r}")
    if kind == "contains":
        ok = assertion["text"].lower() in reply.lower()
        return ok, "" if ok else f"missing {assertion['text']!r}"
    if kind == "not_contains":
        ok = assertion["text"].lower() not in reply.lower()
        return ok, "" if ok else f"must not contain {assertion['text']!r}"
    if kind == "max_words":
        words = len(reply.split())
        return (True, "") if words <= assertion["n"] else (False, f"{words} words, at most {assertion['n']}")
    if kind == "one_of":
        ok = reply.strip().lower() in assertion["values"]
        return ok, "" if ok else f"{reply.strip()!r} is not one of {assertion['values']}"
    raise ValueError(f"unknown assertion type: {kind}")


def run_suite(cases, model):
    report = {"total": len(cases), "passed": 0, "failures": []}
    for case in cases:
        reply = model(render(case["template"], **case["values"]))
        failed = [msg for ok, msg in (check(a, reply) for a in case["assertions"]) if not ok]
        report["failures"] += [(case["name"], msg) for msg in failed]
        report["passed"] += not failed
    return report
