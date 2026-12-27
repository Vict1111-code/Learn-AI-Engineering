import json


def _view_of(result, limit):
    if result is None:
        return None
    text = json.dumps(result, sort_keys=True)
    return text if len(text) <= limit else text[:limit] + "...[cut]"


def run_agent(goal, model, tools, done, max_steps=8, max_result_chars=200):
    notes, last, trace = "", None, []
    for step in range(1, max_steps + 1):
        reply = model({"goal": goal, "notes": notes, "last_result": _view_of(last, max_result_chars)})
        notes = reply.get("notes", notes)
        if reply["action"] == "finish":
            trace.append(("finish", None))
            if done(reply["answer"]):
                return {"status": "done", "answer": reply["answer"], "steps": step, "notes": notes, "trace": trace}
            last = {"error": "not done: " + done(reply["answer"], explain=True)}
            continue
        name = reply["tool"]
        trace.append(("tool", name))
        if name not in tools:
            last = {"error": f"unknown tool {name}"}
        else:
            try:
                last = tools[name](**reply.get("args", {}))
            except Exception as e:
                last = {"error": f"{type(e).__name__}: {e}"}
    return {"status": "step_limit", "answer": None, "steps": max_steps, "notes": notes, "trace": trace}
