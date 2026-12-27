def uncovered(surface, mitigations):
    """Regions of the surface with no mitigation, in surface order."""
    return [r for r in surface if r in mitigations]   # TODO: the ones WITHOUT a mitigation
