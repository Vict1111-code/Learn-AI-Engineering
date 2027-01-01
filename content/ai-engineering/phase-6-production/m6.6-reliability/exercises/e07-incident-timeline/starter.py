def parse(source, line):
    raise NotImplementedError


def timeline(logs):
    return []


def key_times(events):
    return {"start": None, "detected": None, "mitigated": None, "end": None}


def durations(key):
    raise NotImplementedError


def render(events):
    return []
