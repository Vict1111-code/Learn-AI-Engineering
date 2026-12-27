from datetime import datetime, timezone

ISO_Z = {"auth.log", "cloud.jsonl"}


def to_utc(value, source):
    """The time as 2027-02-12T22:41:59Z."""
    if source in ISO_Z:
        when = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    elif source == "web.jsonl":
        when = datetime.strptime(value, "%d/%b/%Y:%H:%M:%S %z")
    elif source == "process.jsonl":
        when = datetime.fromisoformat(value).replace(tzinfo=timezone.utc)
    elif source == "network.jsonl":
        when = datetime.fromtimestamp(float(value), timezone.utc)
    elif source == "chat.jsonl":
        when = datetime.fromisoformat(value)
    else:
        raise ValueError(f"I do not know how {source} writes the time")
    return when.astimezone(timezone.utc).replace(microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ")


def timeline(rows):
    """The rows in UTC, in the order of time."""
    return sorted(({**r, "time": to_utc(r["time"], r["source"])} for r in rows), key=lambda r: r["time"])
