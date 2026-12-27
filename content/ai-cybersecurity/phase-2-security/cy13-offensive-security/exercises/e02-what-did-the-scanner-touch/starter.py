from collections import Counter


def scanners(log, threshold=3):
    """Sources that returned at least `threshold` not-found results."""
    counts = Counter(src for src, path, code in log)   # TODO: only the 404s
    return sorted(src for src, n in counts.items() if n >= threshold)
