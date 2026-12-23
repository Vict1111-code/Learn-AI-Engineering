import re


def reason(command):
    if command.startswith("!"):
        return "exception"
    if command == "ALL":
        return "everything"
    if any(sign in command for sign in "*?["):
        return "pattern"
    if not command.startswith("/"):
        return "no full path"
    return "not agreed" if " " in command else "any arguments"


def review(text, agreed):
    """Every sudo command that nobody agreed to: (who, command, reason)."""
    found = set()
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(("#", "Defaults")):
            continue
        who, rest = line.split(None, 1)
        commands = re.sub(r"^\s*\([^)]*\)", "", rest.split("=", 1)[1])
        for command in commands.split(","):
            command = " ".join(re.sub(r"^\s*([A-Z_]+:\s*)+", "", command).split())
            if command and command not in agreed.get(who, []):
                found.add((who, command, reason(command)))
    return sorted(found)
