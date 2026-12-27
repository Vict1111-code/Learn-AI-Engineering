import re

HEADER = re.compile(r"^([a-z]+)(\([^)]*\))?(!)?: ")
ORDER = {None: 0, "patch": 1, "minor": 2, "major": 3}


def bump(version, level):
    major, minor, patch = (int(x) for x in version.split("."))
    if level == "major":
        return f"{major + 1}.0.0"
    if level == "minor":
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"


def level_for(message):
    lines = message.splitlines() or [""]
    m = HEADER.match(lines[0])
    if any(line.startswith("BREAKING CHANGE:") for line in lines[1:]) or (m and m.group(3)):
        return "major"
    if not m:
        return None
    return {"feat": "minor", "fix": "patch", "perf": "patch"}.get(m.group(1))


def next_version(current, messages):
    level = max((level_for(m) for m in messages), key=ORDER.get, default=None)
    return bump(current, level) if level else current


def image_tag(version, sha):
    return f"v{version}-{sha[:7]}"
