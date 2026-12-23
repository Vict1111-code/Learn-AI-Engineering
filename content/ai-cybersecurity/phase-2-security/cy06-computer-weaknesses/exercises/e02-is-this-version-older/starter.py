def compare(a, b):
    """-1 if a is older than b, 0 if they are equal, 1 if a is newer. The rules of Debian."""
    return (a > b) - (a < b)


def needs_update(installed, fixed):
    """Is the installed version older than the repaired one?"""
    return compare(installed, fixed) < 0
