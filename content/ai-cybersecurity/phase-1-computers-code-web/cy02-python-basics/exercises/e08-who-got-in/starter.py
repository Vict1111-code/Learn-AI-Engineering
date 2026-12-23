def summarise(events, limit=5):
    """For each address: how often it failed, and whether it got in after at least `limit` failures."""
    result = {}
    for event in events:
        address = event["address"]
        # 1. a new address needs a starting entry
        # 2. count a failure, or look at a success
    return result
