import numpy as np


def five_numbers(values: np.ndarray) -> dict:
    v = np.asarray(values, dtype=float)
    if np.isnan(v).all():
        raise ValueError("no values to describe")
    p25, median, p75 = np.nanpercentile(v, [25, 50, 75])
    return {"min": float(np.nanmin(v)), "p25": float(p25), "median": float(median),
            "p75": float(p75), "max": float(np.nanmax(v))}


def mean_of_lowest(data: np.ndarray, key_col: int, target_col: int, fraction: float = 0.2) -> float:
    if not 0 < fraction <= 1:
        raise ValueError("fraction must be in (0, 1]")
    d = np.asarray(data, dtype=float)
    d = d[~np.isnan(d[:, key_col])]
    if len(d) == 0:
        raise ValueError("no rows with a key")
    k = max(1, int(fraction * len(d)))
    order = np.argsort(d[:, key_col], kind="stable")
    return float(d[order[:k], target_col].mean())


def best_and_worst_profiles(data: np.ndarray, quality_col: int) -> tuple:
    d = np.asarray(data, dtype=float)
    q = d[:, quality_col]
    return d[q == q.max()].mean(axis=0), d[q == q.min()].mean(axis=0)
