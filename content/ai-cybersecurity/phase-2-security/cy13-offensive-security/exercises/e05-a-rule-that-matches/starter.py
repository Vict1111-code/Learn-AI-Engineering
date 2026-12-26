def matches(event, rule):
    """True if the event satisfies every condition in the rule."""
    for field, expected in rule.items():
        if event.get(field) != expected:     # TODO: lists and |contains too
            return False
    return True
