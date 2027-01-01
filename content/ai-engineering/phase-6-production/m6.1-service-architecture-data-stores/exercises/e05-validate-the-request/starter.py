import re

ROUTE = re.compile(r"^/conversations/([A-Za-z0-9_-]+)/messages$")


def validate_message(request, keys, conversations, max_chars=4000):
    """Return (status, body). See README for the order of the checks."""
    raise NotImplementedError


def safe(handler):
    """Return a function that calls handler(request) and turns exceptions into 400 or 500."""
    raise NotImplementedError
