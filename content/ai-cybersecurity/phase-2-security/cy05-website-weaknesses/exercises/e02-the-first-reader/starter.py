import ast


def look(source):
    """The lines where a human should look, with the reason."""
    found = []
    for number, line in enumerate(source.splitlines(), start=1):
        if "execute(f" in line:
            found.append((number, "glued SQL"))
        if "debug=True" in line:
            found.append((number, "debug mode"))
    return found
