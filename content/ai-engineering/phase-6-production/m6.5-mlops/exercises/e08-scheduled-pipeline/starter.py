def parse_schedule(line):
    raise NotImplementedError


def stamp(now):
    raise NotImplementedError


def load(lines, now):
    raise NotImplementedError


def due(schedules, now, done):
    return []


def tick(schedules, now, done, run):
    return []
