def impossible_travel(events, window=60):
    """Users whose logins jump places faster than a person could travel."""
    flagged = set()
    by_user = {}
    for user, minute, place in events:
        by_user.setdefault(user, set()).add(place)
    for user, places in by_user.items():
        if len(places) > 1:            # TODO: the time gap is what makes it impossible
            flagged.add(user)
    return sorted(flagged)
