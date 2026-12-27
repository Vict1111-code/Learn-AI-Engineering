"""Operating controls: log redaction and incident triage."""
import re


def redact(line):
    """Strip secret-shaped tokens from a log line, keep the request id and action."""
    line = re.sub(r"sk-[A-Za-z0-9]{8,}", "[KEY]", line)
    line = re.sub(r"\b\d{13,16}\b", "[CARD]", line)
    line = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "[EMAIL]", line)
    return line


def severity(impact, likelihood):
    """Severity tier from impact x likelihood (each 1-3)."""
    score = impact * likelihood
    if score >= 6:
        return "high"
    if score >= 3:
        return "medium"
    return "low"
