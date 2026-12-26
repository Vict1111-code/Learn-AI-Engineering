def impossible_travel(events, window=60):
    """Users whose logins jump places faster than a person could travel."""
    by_user = {}
    for user, minute, place in events:
        by_user.setdefault(user, []).append((minute, place))
    flagged = set()
    for user, rows in by_user.items():
        rows.sort()
        for (m1, p1), (m2, p2) in zip(rows, rows[1:]):
            if p1 != p2 and (m2 - m1) < window:
                flagged.add(user)
    return sorted(flagged)
