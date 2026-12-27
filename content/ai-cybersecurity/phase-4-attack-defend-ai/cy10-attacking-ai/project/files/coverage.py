"""Surface map for an AI app, and the coverage check that opens an assessment."""

SURFACE = ["training_data", "model", "prompt", "retrieval", "tools", "output"]


def uncovered(surface, mitigations):
    """Regions of `surface` that have no mitigation, in surface order."""
    return [r for r in surface if r not in mitigations]


if __name__ == "__main__":
    mitigations = {"prompt": "separation", "output": "strict parsing"}
    print("regions with no mitigation:", uncovered(SURFACE, mitigations))
