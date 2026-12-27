import json


def parse_action(output, allowed):
    """Turn untrusted model output into a safe action, or refuse."""
    data = json.loads(output)                       # TODO: bad JSON must refuse, not crash
    if data["tool"] in allowed:                     # TODO: check types too
        return {"action": "call", "tool": data["tool"], "args": data.get("args", {})}
    return {"action": "refuse"}
