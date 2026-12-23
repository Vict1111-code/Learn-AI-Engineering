def password_problem(password, username, common):
    """The first thing wrong with a password, or None if nothing is."""
    if len(password) < 15:
        return "too short"
    small = password.lower()
    if username and username.lower() in small:
        return "contains the username"
    for word in common:
        if word.lower() in small:
            return "contains a common password"
    return None
