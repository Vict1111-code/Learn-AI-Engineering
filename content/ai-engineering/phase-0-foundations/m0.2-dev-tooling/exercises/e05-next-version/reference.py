import re

VERSION = re.compile(r"v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)")
HEADER = re.compile(r"(?P<type>[a-z]+)(\([^()]+\))?(?P<bang>!)?: \S")


def parse_version(text: str) -> tuple:
    m = VERSION.fullmatch(text)
    if not m:
        raise ValueError(f"not a version: {text!r}")
    return tuple(int(x) for x in m.groups())


def _kind(message: str) -> int:
    """3 major, 2 minor, 1 patch, 0 nothing."""
    lines = message.splitlines() or [""]
    m = HEADER.match(lines[0])
    if not m:
        return 0
    if m.group("bang") or any(line.startswith("BREAKING CHANGE:") for line in lines[1:]):
        return 3
    return {"feat": 2, "fix": 1, "perf": 1}.get(m.group("type"), 0)


def next_version(current: str, messages: list) -> str:
    major, minor, patch = parse_version(current)
    bump = max((_kind(m) for m in messages), default=0)
    if bump == 0:
        return current
    if bump == 3:
        major, minor, patch = major + 1, 0, 0
    elif bump == 2:
        minor, patch = minor + 1, 0
    else:
        patch += 1
    prefix = "v" if current.startswith("v") else ""
    return f"{prefix}{major}.{minor}.{patch}"
