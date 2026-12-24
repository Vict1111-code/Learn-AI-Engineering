ALL_USERS = "http://acs.amazonaws.com/groups/global/AllUsers"


def get(event, path):
    value = event
    for part in path.split("."):
        if not isinstance(value, dict):
            return None
        value = value.get(part)
    return value


def as_list(x):
    return x if isinstance(x, list) else [] if x is None else [x]


def opened(e):
    if e.get("eventName") == "PutBucketAcl":
        grants = as_list(get(e, "requestParameters.AccessControlPolicy.AccessControlList.Grant"))
        return any(isinstance(g, dict) and get(g, "Grantee.URI") == ALL_USERS for g in grants)
    if e.get("eventName") == "PutBucketPolicy":
        for s in as_list(get(e, "requestParameters.bucketPolicy.Statement")):
            if isinstance(s, dict) and s.get("Effect") == "Allow" and s.get("Principal") in ("*", {"AWS": "*"}):
                return True
    return False


def review(events, public_ok=("kola-website-assets",)):
    """The events that break one of the owner's rules, as (eventID, kind)."""
    found = []
    for e in events:
        name, kind = e.get("eventName"), None
        if opened(e) and get(e, "requestParameters.bucketName") not in public_ok:
            kind = "public_bucket"
        elif name == "CreateAccessKey" and get(e, "requestParameters.userName") not in (None, get(e, "userIdentity.userName")):
            kind = "key_for_someone_else"
        elif name == "ConsoleLogin" and get(e, "additionalEventData.MFAUsed") == "No":
            kind = "login_without_mfa"
        elif name in ("StopLogging", "DeleteTrail"):
            kind = "logging_stopped"
        if kind:
            found.append((e.get("eventID"), kind))
    return found
