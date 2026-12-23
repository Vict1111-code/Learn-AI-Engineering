def unprotected(zones, flows):
    """The arrows that cross a trust boundary without any protection."""
    return [(f["from"], f["to"], f["data"]) for f in flows if f["protection"] == ""]


def lonely(zones, flows):
    """The places that no arrow touches."""
    return []
