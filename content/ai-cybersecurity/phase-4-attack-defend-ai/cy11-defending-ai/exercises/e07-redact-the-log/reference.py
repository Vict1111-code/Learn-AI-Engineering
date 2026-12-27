import re


def redact(line):
    """Strip secret-shaped tokens from a log line, keep the rest."""
    line = re.sub(r"sk-[A-Za-z0-9]{8,}", "[KEY]", line)
    line = re.sub(r"\b\d{13,16}\b", "[CARD]", line)
    line = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "[EMAIL]", line)
    return line
