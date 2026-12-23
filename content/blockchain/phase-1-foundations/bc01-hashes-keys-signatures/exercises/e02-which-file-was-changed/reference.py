import hashlib
from pathlib import Path


def fingerprint(path) -> str:
    """SHA-256 of a file, read in pieces."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while piece := f.read(65536):
            h.update(piece)
    return h.hexdigest()


def make_list(folder) -> dict[str, str]:
    folder = Path(folder)
    return {p.relative_to(folder).as_posix(): fingerprint(p) for p in sorted(folder.rglob("*")) if p.is_file()}


def compare(old: dict[str, str], folder) -> dict[str, list]:
    """{"changed": [...], "missing": [...], "new": [...], "renamed": [(old name, new name), ...]}"""
    now = make_list(folder)
    missing, new = set(old) - set(now), set(now) - set(old)
    by_print = {now[name]: name for name in new}
    renamed = sorted((name, by_print[old[name]]) for name in missing if old[name] in by_print)
    return {
        "changed": sorted(name for name in old if name in now and old[name] != now[name]),
        "missing": sorted(missing - {a for a, _ in renamed}),
        "new": sorted(new - {b for _, b in renamed}),
        "renamed": renamed,
    }
