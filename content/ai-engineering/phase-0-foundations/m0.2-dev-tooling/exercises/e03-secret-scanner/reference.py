import re

_AWS = re.compile(r"AKIA[0-9A-Z]{16}")
_GENERIC = re.compile(
    r"""(?ix)
    [\w.-]*(?:key|secret|token|password)[\w.-]*   # name
    \s*[:=]\s*
    (?P<q>["'])(?P<val>[^"']{12,})(?P=q)
    """
)
_PLACEHOLDER = ("example", "changeme", "your_", "xxxx", "<")


def scan_text(text: str) -> list:
    findings = []
    for i, line in enumerate(text.splitlines(), start=1):
        if _AWS.search(line):
            findings.append({"line": i, "kind": "aws_access_key"})
        if "-----BEGIN" in line and "PRIVATE KEY-----" in line:
            findings.append({"line": i, "kind": "private_key"})
        m = _GENERIC.search(line)
        if m and not any(p in m["val"].lower() for p in _PLACEHOLDER):
            findings.append({"line": i, "kind": "generic_secret"})
    return findings
