import re

RULE = re.compile(
    r"ignore (the |your )?(previous|above) instructions"
    r"|you are now"
    r"|system\s*:"
    r"|disregard.*(rules|instructions)",
    re.IGNORECASE,
)


def flag(text):
    """Return 'review' if the text looks like a smuggled instruction, else 'ok'."""
    return "review" if RULE.search(text) else "ok"
