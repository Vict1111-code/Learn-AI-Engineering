from collections import Counter


def scanners(log, threshold=3):
    """Sources that returned at least `threshold` not-found results."""
    counts = Counter(src for src, path, code in log if code == 404)
    return sorted(src for src, n in counts.items() if n >= threshold)
