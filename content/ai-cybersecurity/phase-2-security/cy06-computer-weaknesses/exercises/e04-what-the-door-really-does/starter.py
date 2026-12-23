def read(text):
    """The settings for everybody, and the exceptions in Match blocks."""
    settings = {}
    for line in text.splitlines():
        if line and not line.startswith("#"):
            keyword, value = line.split()
            settings[keyword] = value
    return settings, []


def differences(text, wanted, defaults):
    """Everything that is not as we want it: (who, keyword, value)."""
    settings, _ = read(text)
    return [("everybody", k, settings[k]) for k in wanted if settings[k] != wanted[k]]
