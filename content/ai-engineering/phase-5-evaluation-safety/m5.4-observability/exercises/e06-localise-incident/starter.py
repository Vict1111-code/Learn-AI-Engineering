def bad_rate(events):
    """The share of bad events, rounded to 4 places (0.0 for none)."""
    raise NotImplementedError


def split_by(events, attr):
    """A dict from each value of attrs[attr] to (bad, total)."""
    raise NotImplementedError


def suspects(baseline, incident, attrs, min_count=20):
    """(attr, value, baseline_rate, incident_rate, lift) rows, the biggest lift first."""
    raise NotImplementedError


def first_bad_hour(events, attr, value, threshold, min_count=1):
    """The first hour where that value's bad rate reaches the threshold, or None."""
    raise NotImplementedError
