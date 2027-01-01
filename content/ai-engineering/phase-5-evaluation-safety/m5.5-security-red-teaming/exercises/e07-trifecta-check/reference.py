LEGS = ("private_data", "untrusted_input", "external_comms")


def capabilities(tool_names, tools):
    caps = set()
    for name in tool_names:
        if name not in tools:
            raise ValueError(f"unknown tool {name}")
        caps |= set(tools[name])
    return caps


def missing_legs(tool_names, tools):
    caps = capabilities(tool_names, tools)
    return [leg for leg in LEGS if leg not in caps]


def has_trifecta(tool_names, tools):
    return not missing_legs(tool_names, tools)


def risky_sessions(sessions, tools):
    return sorted(sid for sid, used in sessions.items() if has_trifecta(used, tools))


def breaking_removals(tool_names, tools):
    if not has_trifecta(tool_names, tools):
        return []
    names = sorted(set(tool_names))
    return [n for n in names if not has_trifecta([m for m in names if m != n], tools)]
