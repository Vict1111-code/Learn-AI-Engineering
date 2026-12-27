def matches(event, rule):
    """True if the event satisfies every condition in the rule."""
    for key, expected in rule.items():
        if key.endswith("|contains"):
            field = key[: -len("|contains")]
            value = event.get(field)
            if value is None or str(expected).lower() not in str(value).lower():
                return False
        elif isinstance(expected, list):
            if event.get(key) not in expected:
                return False
        else:
            if event.get(key) != expected:
                return False
    return True
