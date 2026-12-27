def matches(detection, event):
    """True if the event fits the rule's detection."""
    selection = detection["selection"]
    return all(event.get(field) == value for field, value in selection.items())
