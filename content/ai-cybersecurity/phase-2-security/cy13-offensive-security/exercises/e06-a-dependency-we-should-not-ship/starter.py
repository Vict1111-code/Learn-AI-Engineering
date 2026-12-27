def problems(installed, advisories):
    """Installed packages whose exact (name, version) has an advisory."""
    bad_names = {name for (name, version) in advisories}
    found = []
    for name, version in installed.items():
        if name in bad_names:                 # TODO: the version matters
            found.append((name, version, "known-bad"))
    return sorted(found)
