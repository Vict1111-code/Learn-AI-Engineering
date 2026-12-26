import re


def redact(text):
    """Replace captured secrets with [redacted]."""
    text = re.sub(r"(?i)\b(password|token|secret|api_key)\b\s*[:=]\s*\S+",
                  lambda m: f"{m.group(1).lower()}: [redacted]", text)
    text = re.sub(r"(?i)(authorization\s*:\s*bearer)\s+\S+",
                  lambda m: f"{m.group(1)} [redacted]", text)
    return text
