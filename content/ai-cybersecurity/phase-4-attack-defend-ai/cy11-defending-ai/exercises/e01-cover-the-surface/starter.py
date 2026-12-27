def coverage(surface, controls):
    """Which surface regions have a control and which are still open."""
    covered = [r for r in surface if r in controls]
    return {"covered": covered, "open": []}   # TODO: compute the open regions too
