import re

SECRET = re.compile(r"(?i)\b(token|password|api_key|secret)\b\s*[:=]\s*\S+")


def audit(user, tool, args, decision, outcome):
    """Build one audit record, with secrets in the arguments redacted."""
    def redact(value):
        return SECRET.sub(lambda m: f"{m.group(1).lower()}: [redacted]", str(value))
    safe_args = {k: redact(v) for k, v in args.items()}
    return {"user": user, "tool": tool, "args": safe_args, "decision": decision, "outcome": outcome}
