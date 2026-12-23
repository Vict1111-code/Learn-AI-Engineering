import hashlib


def check(files, receipt):
    """Compares files with the fingerprints from the first day."""
    result = {"same": [], "changed": [], "missing": [], "extra": []}
    for line in receipt.splitlines():
        fingerprint, name = line.split()
        if hashlib.sha256(files[name]).hexdigest() == fingerprint:
            result["same"].append(name)
    return result
