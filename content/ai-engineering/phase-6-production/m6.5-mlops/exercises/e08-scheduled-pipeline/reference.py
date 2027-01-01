import re

TIME = re.compile(r"(\d\d):(\d\d)")


def parse_schedule(line):
    parts = [p.strip() for p in line.split(";")]
    if len(parts) != 3 or not parts[0] or not parts[2]:
        raise ValueError(line)
    m = TIME.fullmatch(parts[1])
    if not m or int(m.group(1)) > 23 or int(m.group(2)) > 59:
        raise ValueError(line)
    return {"name": parts[0], "time": (int(m.group(1)), int(m.group(2))), "dataset": parts[2]}


def stamp(now):
    return now.strftime("[%d/%m/%Y %H:%M]")


def load(lines, now):
    schedules, log = [], []
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            schedules.append(parse_schedule(line))
        except ValueError:
            log.append(f"{stamp(now)} Error: malformed schedule: {line}")
    return schedules, log


def due(schedules, now, done):
    today = now.date().isoformat()
    ready = [s for s in schedules if s["time"] <= (now.hour, now.minute) and (s["name"], today) not in done]
    return [s["name"] for s in sorted(ready, key=lambda s: (s["time"], s["name"]))]


def tick(schedules, now, done, run):
    today = now.date().isoformat()
    by_name = {s["name"]: s for s in schedules}
    log = []
    for name in due(schedules, now, done):
        try:
            run(name, by_name[name]["dataset"])
        except Exception as error:  # noqa: BLE001 - a failing job must not stop the others
            log.append(f"{stamp(now)} Error: {name} failed: {error}")
            continue
        done.add((name, today))
        log.append(f"{stamp(now)} {name} finished")
    return log
