def decide(tool_name, allowed, risky):
    """Sort a requested tool into 'auto', 'needs_human' or 'refuse'."""
    if tool_name in risky:                 # TODO: refuse the unknown first
        return "needs_human"
    if tool_name not in allowed:
        return "refuse"
    return "auto"
