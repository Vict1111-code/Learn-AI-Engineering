def scan(rule, data):
    """True if the file has what the rule describes."""
    for s in rule["strings"].values():
        if "text" in s and s["text"].encode() in data:
            return True
    return False
