import re
from datetime import datetime

LINE = re.compile(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ) (INFO|WARN|ERROR) (.*)")


def parse(source, line):
    m = LINE.fullmatch(line.strip())
    if not m:
        raise ValueError(line)
    return {"time": datetime.strptime(m.group(1), "%Y-%m-%dT%H:%M:%SZ"), "source": source,
            "level": m.group(2), "message": m.group(3)}


def timeline(logs):
    events = []
    for source in sorted(logs):
        events.extend(parse(source, line) for line in logs[source] if line.strip())
    return sorted(events, key=lambda e: e["time"])      # sorted() is stable


def key_times(events):
    errors = [e["time"] for e in events if e["level"] == "ERROR"]
    start = errors[0] if errors else None

    def first(pred):
        if start is None:
            return None
        return next((e["time"] for e in events if e["time"] >= start and pred(e)), None)

    return {"start": start,
            "detected": first(lambda e: e["source"] == "alerts"),
            "mitigated": first(lambda e: e["source"] == "oncall" and e["message"].startswith("mitigated")),
            "end": errors[-1] if errors else None}


def durations(key):
    def minutes(name):
        if key["start"] is None or key[name] is None:
            return None
        return round((key[name] - key["start"]).total_seconds() / 60, 1)

    return {"to_detect": minutes("detected"), "to_mitigate": minutes("mitigated"), "user_impact": minutes("end")}


def render(events):
    return [f"{e['time']:%H:%M:%S} {e['source']:8} {e['level']} {e['message']}" for e in events]
