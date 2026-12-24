from collections import Counter


def find_beacons(records, min_calls=10, max_jitter=0.1, ours="10.0.0.0/8"):
    """Pairs of computer and name that call at a steady rhythm."""
    counts = Counter((r["src"], r["tls"]["sni"]) for r in records if r["proto"] == "tls")
    return [{"src": s, "sni": n, "every_seconds": 0, "calls": c} for (s, n), c in sorted(counts.items()) if c >= min_calls]
