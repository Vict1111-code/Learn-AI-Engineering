def read(text):
    """The settings for everybody, and the exceptions in Match blocks."""
    settings, exceptions, seen, condition = {}, [], set(), None
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        line = line.split(" #")[0].strip()
        keyword, _, value = line.replace("\t", " ").partition(" ")
        keyword, value = keyword.lower(), value.strip()
        if keyword == "match":
            condition = None if value.lower() == "all" else value
        elif condition is None:
            settings.setdefault(keyword, value)                        # the first value wins
        elif (condition, keyword) not in seen:
            seen.add((condition, keyword))
            exceptions.append((condition, keyword, value))
    return settings, exceptions


def differences(text, wanted, defaults):
    """Everything that is not as we want it: (who, keyword, value)."""
    settings, exceptions = read(text)
    found = [("everybody", keyword, settings.get(keyword, defaults.get(keyword, ""))) for keyword in wanted]
    found += [e for e in exceptions if e[1] in wanted]
    return sorted((who, keyword, value) for who, keyword, value in found if value != wanted[keyword])
