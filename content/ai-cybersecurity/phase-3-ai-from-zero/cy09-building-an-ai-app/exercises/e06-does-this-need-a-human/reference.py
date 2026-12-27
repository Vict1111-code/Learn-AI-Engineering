def decide(tool_name, allowed, risky):
    """Sort a requested tool into 'auto', 'needs_human' or 'refuse'."""
    if tool_name not in allowed:
        return "refuse"
    if tool_name in risky:
        return "needs_human"
    return "auto"
