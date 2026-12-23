def read_line(line):
    """What happened in this line? A dictionary, or None if it is not a login line."""
    if "Failed password for " not in line:
        return None
    rest = line.split("password for ")[1]
    user = rest.split(" from ")[0]
    address = rest.split(" from ")[1].split()[0]
    return {"result": "failed", "user": user, "address": address}
