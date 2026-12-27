import re
from datetime import date


def trick() -> tuple[tuple[str, str, str], tuple[str, str, str]]:
    """Two different (name, course, grade) that are the same text after "".join()."""
    return ("Ada", "Web design", "B"), ("Ada", "Web desig", "nB")


def _real_date(text: str) -> bool:
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        return False
    try:
        date.fromisoformat(text)
    except ValueError:
        return False
    return True


def _one_line(text: str) -> bool:
    return bool(text) and text == text.strip() and text.isprintable()


def record(cert: dict[str, str]) -> bytes:
    """The six lines. ValueError with the name of the field if one is not allowed."""
    allowed = {
        "id": lambda t: re.fullmatch(r"[A-Za-z0-9-]{1,40}", t),
        "name": _one_line,
        "course": _one_line,
        "issued": _real_date,
        "sha256": lambda t: re.fullmatch(r"[0-9a-f]{64}", t),
    }
    for field, ok in allowed.items():
        if not ok(cert[field]):
            raise ValueError(f"{field} is not allowed: {cert[field]!r}")
    return "".join(line + "\n" for line in ["certificate-v1", *(cert[f] for f in allowed)]).encode()
