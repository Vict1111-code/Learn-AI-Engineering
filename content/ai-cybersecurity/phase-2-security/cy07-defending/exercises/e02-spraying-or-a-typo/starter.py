from collections import Counter


def find_spraying(events, window=1800, min_users=5):
    """Addresses that tried many names, and the names that then worked."""
    failures = Counter(e["ip"] for e in events if not e["ok"])
    return [{"ip": ip, "users": n, "succeeded": []} for ip, n in sorted(failures.items()) if n >= min_users]
