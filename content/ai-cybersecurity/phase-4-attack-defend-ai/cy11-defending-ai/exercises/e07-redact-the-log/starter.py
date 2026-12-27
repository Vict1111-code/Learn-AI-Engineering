import re


def redact(line):
    """Strip secret-shaped tokens from a log line, keep the rest."""
    line = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "[EMAIL]", line)
    return line   # TODO: also redact API keys and card-like numbers
