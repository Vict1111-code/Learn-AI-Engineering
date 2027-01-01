def parse_line(line):
    raise NotImplementedError


def read(lines):
    raise NotImplementedError


def outages(probes):
    return []


def downtime_seconds(probes):
    return 0


def gaps(probes, interval=5, tolerance=3):
    return []


def availability(probes):
    return 1.0
