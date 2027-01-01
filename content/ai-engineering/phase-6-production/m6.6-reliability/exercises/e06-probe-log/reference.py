import re
from datetime import datetime

LINE = re.compile(r"(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) - (UP|DOWN)")


def parse_line(line):
    m = LINE.fullmatch(line.strip())
    if not m:
        raise ValueError(line)
    return datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S"), m.group(2)


def read(lines):
    probes, bad = [], 0
    for line in lines:
        if not line.strip():
            continue
        try:
            probes.append(parse_line(line))
        except ValueError:
            bad += 1
    return probes, bad


def outages(probes):
    out, start = [], None
    for when, status in probes:
        if status == "DOWN" and start is None:
            start = when
        elif status == "UP" and start is not None:
            out.append((start, when))
            start = None
    if start is not None:
        out.append((start, None))
    return out


def downtime_seconds(probes):
    return int(sum((end - start).total_seconds() for start, end in outages(probes) if end is not None))


def gaps(probes, interval=5, tolerance=3):
    return [(a[0], b[0]) for a, b in zip(probes, probes[1:]) if (b[0] - a[0]).total_seconds() > interval * tolerance]


def availability(probes):
    if len(probes) < 2:
        return 1.0
    span = (probes[-1][0] - probes[0][0]).total_seconds()
    if span == 0:
        return 1.0
    down = sum(((end or probes[-1][0]) - start).total_seconds() for start, end in outages(probes))
    return round(1 - down / span, 4)
