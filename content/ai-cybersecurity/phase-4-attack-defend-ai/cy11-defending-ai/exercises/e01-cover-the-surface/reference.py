def coverage(surface, controls):
    """Which surface regions have a control and which are still open."""
    return {
        "covered": [r for r in surface if r in controls],
        "open": [r for r in surface if r not in controls],
    }
