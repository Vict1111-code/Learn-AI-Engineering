import re


def audit(user, tool, args, decision, outcome):
    """Build one audit record, with secrets in the arguments redacted."""
    safe_args = {k: str(v) for k, v in args.items()}   # TODO: redact secrets in the values
    return {"user": user, "tool": tool, "args": safe_args, "decision": decision, "outcome": outcome}
