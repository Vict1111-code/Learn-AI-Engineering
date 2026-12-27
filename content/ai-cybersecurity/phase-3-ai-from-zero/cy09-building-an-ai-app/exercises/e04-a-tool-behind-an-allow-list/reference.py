def dispatch(name, args, allowed):
    """Run a tool only if it is on the allow-list."""
    if name not in allowed:
        return {"ok": False, "error": "tool not allowed"}
    return {"ok": True, "result": allowed[name](**args)}
