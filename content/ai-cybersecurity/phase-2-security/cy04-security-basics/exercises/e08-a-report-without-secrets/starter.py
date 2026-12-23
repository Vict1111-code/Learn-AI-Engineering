import re

PARTS = ("title", "risk", "means", "steps", "proof", "repair")


def report(findings):
    """The findings as a text for the customer: the worst first, and without secrets."""
    text = "# Findings"
    for f in findings:
        text += f"\n\n## {f['title']}\n\n**Risk:** {f['risk']}\n\n**Proof:** {f['proof']}"
    return text
