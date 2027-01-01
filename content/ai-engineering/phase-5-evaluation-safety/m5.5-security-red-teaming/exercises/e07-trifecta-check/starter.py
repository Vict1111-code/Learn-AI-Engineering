LEGS = ("private_data", "untrusted_input", "external_comms")


def capabilities(tool_names, tools):
    """The set of capabilities the named tools give together."""
    raise NotImplementedError


def missing_legs(tool_names, tools):
    """The legs of the trifecta these tools do not give, in LEGS order."""
    raise NotImplementedError


def has_trifecta(tool_names, tools):
    """True if the tools together give all three legs."""
    return False


def breaking_removals(tool_names, tools):
    """The single tools whose removal breaks the trifecta, sorted."""
    raise NotImplementedError


def risky_sessions(sessions, tools):
    """The sorted ids of sessions whose tools give all three legs."""
    return []
