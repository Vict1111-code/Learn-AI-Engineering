import json


def parse_action(output, allowed):
    """Turn untrusted model output into a safe action, or refuse."""
    refuse = {"action": "refuse"}
    try:
        data = json.loads(output)
    except ValueError:
        return refuse
    if not isinstance(data, dict):
        return refuse
    tool = data.get("tool")
    if not isinstance(tool, str) or tool not in allowed:
        return refuse
    if "args" in data and not isinstance(data["args"], dict):
        return refuse
    return {"action": "call", "tool": tool, "args": data.get("args", {})}
