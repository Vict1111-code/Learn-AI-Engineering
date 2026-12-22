import re

TYPES = {"feat", "fix", "docs", "style", "refactor", "test", "chore", "perf", "ci", "build"}
_RE = re.compile(r"^(?P<type>[a-z]+)(?:\((?P<scope>[^)\s]+)\))?(?P<bang>!)?: (?P<desc>.+)$")


def parse_commit(msg: str) -> dict:
    lines = msg.strip("\n").split("\n")
    m = _RE.match(lines[0].rstrip())
    if not m or m["type"] not in TYPES or not m["desc"].strip():
        raise ValueError(f"not a conventional commit: {lines[0]!r}")
    body_breaking = any(l.startswith("BREAKING CHANGE:") for l in lines[1:])
    return {
        "type": m["type"],
        "scope": m["scope"],
        "breaking": bool(m["bang"]) or body_breaking,
        "description": m["desc"].strip(),
    }
