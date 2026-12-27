"""Defensive controls: surface coverage, the layered gate, the poison check."""
import numpy as np

SURFACE = ["training_data", "model", "prompt", "retrieval", "tools", "output"]


def coverage(surface, controls):
    """Which regions have a control and which are still open, in surface order."""
    return {
        "covered": [r for r in surface if r in controls],
        "open": [r for r in surface if r not in controls],
    }


def decide(action, injection_flagged, risky):
    """Refuse a flagged input, send a risky action to a human, else run it."""
    if injection_flagged:
        return "refuse"
    if action in risky:
        return "human"
    return "auto"


def poison_flags(batch, reference_centre, threshold):
    """True where a row is farther than threshold from the trusted centre."""
    batch = np.asarray(batch, dtype=float)
    reference_centre = np.asarray(reference_centre, dtype=float)
    return np.linalg.norm(batch - reference_centre, axis=1) > threshold
