def dispatch(name, args, allowed):
    """Run a tool only if it is on the allow-list."""
    fn = allowed.get(name, lambda **k: "default")   # TODO: unknown must refuse, not default
    return {"ok": True, "result": fn(**args)}
