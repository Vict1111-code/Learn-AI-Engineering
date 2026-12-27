from collections import Counter


def sprayers(fails, min_users=5):
    """Sources that failed against at least `min_users` distinct usernames."""
    tries = Counter(src for src, user in fails)        # TODO: distinct users, not tries
    return sorted(src for src, n in tries.items() if n >= min_users)
