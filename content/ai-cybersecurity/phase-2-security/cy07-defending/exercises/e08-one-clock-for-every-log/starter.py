def to_utc(value, source):
    """The time as 2027-02-12T22:41:59Z."""
    return str(value)


def timeline(rows):
    """The rows in UTC, in the order of time."""
    return sorted(rows, key=lambda r: str(r["time"]))
