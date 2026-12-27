def decide(action, injection_flagged, risky):
    """Route an action: refuse a flagged input, gate a risky one, else run it."""
    if action in risky:
        return "human"
    return "auto"            # TODO: a flagged input must be refused first
