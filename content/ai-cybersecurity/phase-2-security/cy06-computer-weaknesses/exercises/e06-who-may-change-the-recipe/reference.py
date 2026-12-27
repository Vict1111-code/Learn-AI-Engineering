from pathlib import PurePosixPath


def read(listing):
    """path -> (rights as a number, owner, group, kind)"""
    result = {}
    for line in listing.splitlines():
        if line.strip():
            rights, owner, group, kind, path = line.split(" ", 4)
            result[path] = (int(rights, 8), owner, group, kind)
    return result


def others_can_change(entry):
    rights, owner, group, _ = entry
    return owner != "root" or rights & 0o002 != 0 or (rights & 0o020 != 0 and group != "root")


def changeable(listing, root_runs):
    """Places that root trusts, and that somebody else can change."""
    files = read(listing)
    places = {str(p) for path in root_runs for p in [PurePosixPath(path), *PurePosixPath(path).parents]}
    return sorted(p for p in places if p not in files or others_can_change(files[p]))


def borrowed_crown(listing, allowed):
    """Files with setuid that nobody agreed to."""
    return sorted(path for path, (rights, _, _, kind) in read(listing).items() if kind == "f" and rights & 0o4000 and path not in allowed)


def open_secrets(listing, secrets):
    """Secrets that everybody on this computer can reach."""
    files = read(listing)
    return sorted({path for path in secrets if path not in files or files[path][0] & 0o007})
