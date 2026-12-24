def review(events, public_ok=("kola-website-assets",)):
    """The events that break one of the owner's rules, as (eventID, kind)."""
    found = []
    for e in events:
        if e["eventName"] in ("PutBucketAcl", "PutBucketPolicy"):
            found.append((e["eventID"], "public_bucket"))
        elif e["eventName"] == "CreateAccessKey":
            found.append((e["eventID"], "key_for_someone_else"))
    return found
