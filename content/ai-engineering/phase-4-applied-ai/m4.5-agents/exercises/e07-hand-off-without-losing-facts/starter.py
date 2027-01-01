def run_handoffs(message, agents, start, keep=(), max_steps=6):
    # Follows every hand-off, with no checks and no notes.
    current, path = start, []
    for _ in range(max_steps):
        path.append(current)
        out = agents[current]({"message": message, "notes": [], "from": None, "error": None})
        if "reply" in out:
            return {"status": "answered", "reply": out["reply"], "path": path, "handoffs": len(path) - 1}
        current = out["handoff"]
    return {"status": "step_limit", "reply": None, "path": path, "handoffs": len(path) - 1}
