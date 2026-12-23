def password_problem(password, username, common):
    """The first thing wrong with a password, or None if nothing is."""
    if len(password) < 8:
        return "too short"
