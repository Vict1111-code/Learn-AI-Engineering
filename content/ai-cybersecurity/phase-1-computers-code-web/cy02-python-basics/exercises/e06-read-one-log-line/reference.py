def read_line(line):
    """What happened in this line? A dictionary, or None if it is not a login line."""
    if "Failed password for " in line:
        result = "failed"
    elif "Accepted password for " in line:
        result = "accepted"
    else:
        return None

    rest = line.split("password for ", 1)[1]
    parts = rest.rsplit(" from ", 1)          # the last " from ": the attacker can write one into the username
    if len(parts) != 2:
        return None
    user, tail = parts
    words = tail.split()
    if len(words) < 2 or words[1] != "port":
        return None
    return {"result": result, "user": user.removeprefix("invalid user "), "address": words[0]}
