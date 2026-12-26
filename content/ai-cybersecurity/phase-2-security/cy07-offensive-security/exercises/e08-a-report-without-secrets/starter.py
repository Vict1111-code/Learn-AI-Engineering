import re


def redact(text):
    """Replace captured secrets with [redacted]."""
    return re.sub(r"(?i)password\s*[:=]\s*\S+", "password: [redacted]", text)  # TODO: token, secret, api_key, bearer
