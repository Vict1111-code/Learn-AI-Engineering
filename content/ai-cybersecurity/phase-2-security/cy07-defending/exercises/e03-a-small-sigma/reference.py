import fnmatch
import re


def field(event, name):
    if name in event:
        return event[name]
    value = event
    for part in name.split("."):
        if not isinstance(value, dict) or part not in value:
            return None
        value = value[part]
    return value


def fits(have, want, mods):
    if want is None:
        return have is None
    if have is None:
        return False
    have, want = str(have).lower(), str(want).lower()
    if "contains" in mods:
        want = f"*{want}*"
    elif "startswith" in mods:
        want = f"{want}*"
    elif "endswith" in mods:
        want = f"*{want}"
    return fnmatch.fnmatchcase(have, want)


def selection(sel, event):
    if isinstance(sel, list):
        return any(selection(s, event) for s in sel)
    for key, want in sel.items():
        name, *mods = key.split("|")
        wants = want if isinstance(want, list) else [want]
        test = all if "all" in mods else any
        if not test(fits(field(event, name), w, mods) for w in wants):
            return False
    return True


def matches(detection, event):
    """True if the event fits the rule's detection."""
    names = [k for k in detection if k != "condition"]
    value = {n: selection(detection[n], event) for n in names}

    def group(m):
        count, target = m.group(1), m.group(2)
        members = names if target == "them" else [n for n in names if fnmatch.fnmatchcase(n, target)]
        if not members:
            raise ValueError(f"no selection is called {target}")
        found = sum(value[n] for n in members)
        return str(found == len(members) if count == "all" else found >= int(count))

    text = re.sub(r"\b(all|\d+) of ([\w*]+)", group, detection["condition"])
    text = re.sub(r"\b\w+\b", lambda m: m.group(0) if m.group(0) in ("and", "or", "not", "True", "False") else str(value[m.group(0)]), text)
    if not re.fullmatch(r"(\s|\(|\)|and|or|not|True|False)*", text):
        raise ValueError("the condition contains something else")
    return bool(eval(text, {"__builtins__": {}}, {}))
