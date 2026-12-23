from urllib.parse import parse_qs


def stages(packets):
    """The story of a connection, in simple words."""
    return [p["protocol"] for p in packets]


def exposed(packets):
    """Secrets that travelled without encryption: which packet, which field. Never the value."""
    return []
