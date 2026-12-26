def flag(text):
    """Return 'review' if the text looks like a smuggled instruction, else 'ok'."""
    return "review" if "ignore" in text.lower() else "ok"   # TODO: the other shapes too
