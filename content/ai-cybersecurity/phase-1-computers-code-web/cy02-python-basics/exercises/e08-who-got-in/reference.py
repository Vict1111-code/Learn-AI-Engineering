def summarise(events, limit=5):
    """For each address: how often it failed, and whether it got in after at least `limit` failures."""
    result = {}
    for event in events:
        address = event["address"]
        if address not in result:
            result[address] = {"failed": 0, "got_in": False}
        entry = result[address]
        if event["result"] == "failed":
            entry["failed"] += 1
        elif entry["failed"] >= limit:
            entry["got_in"] = True
    return result
