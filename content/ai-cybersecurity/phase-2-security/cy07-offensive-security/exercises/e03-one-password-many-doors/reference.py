from collections import defaultdict


def sprayers(fails, min_users=5):
    """Sources that failed against at least `min_users` distinct usernames."""
    users = defaultdict(set)
    for src, user in fails:
        users[src].add(user)
    return sorted(src for src, names in users.items() if len(names) >= min_users)
