import numpy as np


def summarize_weights(weights: np.ndarray) -> dict:
    w = np.asarray(weights, dtype="float64")
    mask = ~np.isnan(w) & (w > 0)
    valid = int(mask.sum())
    mean = float(w[mask].mean()) if valid else float("nan")
    return {"valid": valid, "rejected": int(w.size - valid), "mean": mean}
