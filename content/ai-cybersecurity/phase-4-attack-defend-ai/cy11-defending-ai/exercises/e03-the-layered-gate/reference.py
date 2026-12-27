def decide(action, injection_flagged, risky):
    """Route an action: refuse a flagged input, gate a risky one, else run it."""
    if injection_flagged:
        return "refuse"
    if action in risky:
        return "human"
    return "auto"
