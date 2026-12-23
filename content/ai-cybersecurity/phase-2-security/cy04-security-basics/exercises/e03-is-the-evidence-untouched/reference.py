import hashlib


def read_receipt(receipt):
    """The text from sha256sum, as a dictionary: name and fingerprint."""
    expected = {}
    for line in receipt.splitlines():
        if not line.strip():
            continue
        fingerprint, gap, name = line[:64].lower(), line[64:66], line[66:]
        if len(fingerprint) != 64 or not all(c in "0123456789abcdef" for c in fingerprint) or gap not in ("  ", " *") or not name:
            raise ValueError(f"This line of the receipt is damaged: {line!r}")
        expected[name] = fingerprint
    return expected


def check(files, receipt):
    """Compares files with the fingerprints from the first day."""
    expected = read_receipt(receipt)
    result = {"same": [], "changed": [], "missing": sorted(set(expected) - set(files)), "extra": sorted(set(files) - set(expected))}
    for name in sorted(set(files) & set(expected)):
        fits = hashlib.sha256(files[name]).hexdigest() == expected[name]
        result["same" if fits else "changed"].append(name)
    return result
