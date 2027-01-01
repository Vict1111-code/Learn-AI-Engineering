import numpy as np


def gap_matrix(strength: np.ndarray) -> np.ndarray:
    s = np.asarray(strength, dtype=float)
    return s[:, None] - s[None, :]


def best_pairs(gaps: np.ndarray) -> list:
    g = np.asarray(gaps, dtype=float)
    n = g.shape[0]
    if g.ndim != 2 or g.shape[1] != n or n < 2 or n % 2:
        raise ValueError("need a square table for an even number of teams")
    cost = (g ** 2).tolist()

    def solve(left):
        if not left:
            return 0.0, []
        first, rest = left[0], left[1:]
        best = None
        for k, partner in enumerate(rest):
            sub_cost, sub_pairs = solve(rest[:k] + rest[k + 1:])
            total = cost[first][partner] + sub_cost
            if best is None or total < best[0]:
                best = (total, [(first, partner)] + sub_pairs)
        return best

    return sorted(solve(tuple(range(n)))[1])
