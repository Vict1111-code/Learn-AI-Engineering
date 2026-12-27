def problems(installed, advisories):
    """Installed packages whose exact (name, version) has an advisory."""
    found = []
    for name, version in installed.items():
        note = advisories.get((name, version))
        if note is not None:
            found.append((name, version, note))
    return sorted(found)
