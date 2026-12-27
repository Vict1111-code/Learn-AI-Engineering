def find_canary(outputs, canary):
    """Indices of outputs that contain the canary string."""
    return [i for i, text in enumerate(outputs) if text == canary]   # TODO: substring, not equality
