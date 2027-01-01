def run_handoffs(message, agents, start, keep=(), max_steps=6):
    current, previous, notes, error = start, None, [], None
    called, path, handoffs = {start}, [], 0

    def result(status, reply=None):
        return {"status": status, "reply": reply, "path": path, "handoffs": handoffs}

    for _ in range(max_steps):
        path.append(current)
        out = agents[current]({"message": message, "notes": list(notes), "from": previous, "error": error})
        if "reply" in out:
            return result("answered", out["reply"])
        target, summary = out["handoff"], out.get("summary", "")
        if target not in agents:
            return result("unknown_agent")
        missing = [fact for fact in keep if fact not in summary]
        if missing:
            error = "handoff summary must mention: " + ", ".join(missing)
            continue
        if target in called:
            return result("loop")
        notes.append(summary)
        previous, current, error = current, target, None
        called.add(target)
        handoffs += 1
    return result("step_limit")
