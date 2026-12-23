def check_places(zones, flows):
    for flow in flows:
        for place in (flow["from"], flow["to"]):
            if place not in zones:
                raise ValueError(f"{place!r} is in an arrow, but not in the drawing. Which zone is it in?")


def unprotected(zones, flows):
    """The arrows that cross a trust boundary without any protection."""
    check_places(zones, flows)
    return [(f["from"], f["to"], f["data"]) for f in flows
            if zones[f["from"]] != zones[f["to"]] and not (f.get("protection") or "").strip()]


def lonely(zones, flows):
    """The places that no arrow touches."""
    check_places(zones, flows)
    touched = {place for f in flows for place in (f["from"], f["to"])}
    return sorted(set(zones) - touched)
