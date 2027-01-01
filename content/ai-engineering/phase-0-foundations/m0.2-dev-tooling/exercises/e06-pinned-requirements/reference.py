import re

LINE = re.compile(r"(?P<name>[A-Za-z0-9][A-Za-z0-9._-]*)\s*(\[[^\]]*\])?\s*==\s*(?P<version>[^\s;]+)\s*(;.*)?")


def normalise(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def parse_requirements(text: str) -> dict:
    out = {}
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.split(" #", 1)[0].strip()
        if not line or line.startswith("#") or line.startswith("-"):
            continue
        m = LINE.fullmatch(line)
        if not m:
            raise ValueError(f"line {number} is not pinned with ==: {line}")
        name, version = normalise(m.group("name")), m.group("version")
        if name in out and out[name] != version:
            raise ValueError(f"line {number}: {name} is pinned twice ({out[name]} and {version})")
        out[name] = version
    return out


def compare(required: dict, installed: dict) -> dict:
    have = {normalise(k): v for k, v in installed.items()}
    want = {normalise(k): v for k, v in required.items()}
    return {
        "missing": sorted(n for n in want if n not in have),
        "wrong": {n: (want[n], have[n]) for n in sorted(want) if n in have and have[n] != want[n]},
        "extra": sorted(n for n in have if n not in want),
    }
