def parse(line):
    """One login as a dictionary, or None."""
    words = line.split()
    return {"time": words[0], "host": words[1], "user": words[8], "ip": words[10],
            "ok": words[3] == "Accepted", "method": words[4], "invalid": False}
