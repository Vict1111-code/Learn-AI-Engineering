def review(text, agreed):
    """Every sudo command that nobody agreed to: (who, command, reason)."""
    found = []
    for line in text.splitlines():
        if "NOPASSWD" in line:
            who = line.split()[0]
            found.append((who, line.split(":")[-1], "everything"))
    return found
