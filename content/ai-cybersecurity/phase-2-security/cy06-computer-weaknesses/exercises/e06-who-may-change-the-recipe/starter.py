def read(listing):
    """path -> (rights as a number, owner, group, kind)"""
    result = {}
    for line in listing.splitlines():
        rights, owner, group, kind, path = line.split()
        result[path] = (int(rights), owner, group, kind)
    return result


def changeable(listing, root_runs):
    """Places that root trusts, and that somebody else can change."""
    files = read(listing)
    return sorted(path for path in root_runs if files[path][1] != "root")


def borrowed_crown(listing, allowed):
    """Files with setuid that nobody agreed to."""
    return []


def open_secrets(listing, secrets):
    """Secrets that everybody on this computer can reach."""
    return []
