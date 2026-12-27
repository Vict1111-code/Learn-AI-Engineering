def hourly(events):
    raise NotImplementedError


def baseline(counts, hours):
    raise NotImplementedError


def alert_hours(counts, threshold, min_n):
    raise NotImplementedError


def incidents(counts, threshold, min_n, run=2):
    raise NotImplementedError


def threshold_for(base, factor, floor):
    raise NotImplementedError
