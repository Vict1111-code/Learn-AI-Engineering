import re

PARTS = ("title", "risk", "means", "steps", "proof", "repair")
ORDER = ["high", "medium", "low"]


def hide(text):
    return re.sub(r"(password|session|token|key)=[^\s&;]+", r"\1=[hidden]", text, flags=re.IGNORECASE)


def check(finding):
    for part in PARTS:
        if not finding.get(part):
            raise ValueError(f"The finding {finding.get('title')!r} has no {part}.")
    if finding["risk"] not in ORDER:
        raise ValueError(f"The finding {finding['title']!r} has a strange risk: {finding['risk']!r}.")


def report(findings):
    """The findings as a text for the customer: the worst first, and without secrets."""
    if not findings:
        return "# Findings\n\nNothing was found. That does not mean that there is nothing."
    for finding in findings:
        check(finding)
    parts = ["# Findings"]
    for number, f in enumerate(sorted(findings, key=lambda f: ORDER.index(f["risk"])), start=1):
        parts += [
            f"## {number}. {f['title']}",
            f"**Risk:** {f['risk']}",
            f"**What it means:** {f['means']}",
            "**See it yourself:**",
            "\n".join(f"{i}. {step}" for i, step in enumerate(f["steps"], start=1)),
            f"**Proof:** {f['proof']}",
            f"**How to repair it:** {f['repair']}",
        ]
    return hide("\n\n".join(parts))
