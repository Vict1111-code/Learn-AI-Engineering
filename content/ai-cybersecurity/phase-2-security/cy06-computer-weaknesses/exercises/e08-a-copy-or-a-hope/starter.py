def check(needs, copies, now):
    """What is wrong with our copies: (name, problem)."""
    return [(name, "no good copy") for name in needs if not any(c["of"] == name for c in copies)]
