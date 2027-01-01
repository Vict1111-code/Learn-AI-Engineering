def _refs(args):
    for value in args.values():
        if isinstance(value, str) and value.startswith("$") and "." in value:
            yield value[1:].split(".", 1)


def _check(plan, done_ids):
    ids = [s["id"] for s in plan]
    known = set(ids) | set(done_ids)
    if len(set(ids)) != len(ids) or set(ids) & set(done_ids):
        raise ValueError("duplicate step id")
    for s in plan:
        needs = s.get("needs", [])
        for n in needs:
            if n not in known:
                raise ValueError(f"{s['id']} needs unknown step {n}")
        for ref, _ in _refs(s["args"]):
            if ref not in needs:
                raise ValueError(f"{s['id']} uses {ref} without needing it")
    finished = set(done_ids)
    left = list(plan)
    while left:
        ready = [s for s in left if set(s.get("needs", [])) <= finished]
        if not ready:
            raise ValueError("the needs form a cycle")
        finished.add(ready[0]["id"])
        left.remove(ready[0])


def _run(step, tools, results):
    args = {}
    for k, v in step["args"].items():
        if isinstance(v, str) and v.startswith("$") and "." in v:
            ref, key = v[1:].split(".", 1)
            v = results[ref][key]
        args[k] = v
    if step["tool"] not in tools:
        return None, f"unknown tool {step['tool']}"
    try:
        out = tools[step["tool"]](**args)
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"
    for key in step.get("expect", []):
        if not isinstance(out, dict) or key not in out:
            return None, f"missing key {key}"
    return out, None


def run_plan(plan, tools, replan, max_replans=1):
    results, order, replans = {}, [], 0
    _check(plan, [])
    pending = list(plan)
    while pending:
        step = next(s for s in pending if set(s.get("needs", [])) <= set(results))
        out, reason = _run(step, tools, results)
        if reason is None:
            results[step["id"]] = out
            order.append(step["id"])
            pending.remove(step)
            continue
        error = f"{step['id']}: {reason}"
        if replans >= max_replans:
            return {"status": "failed", "results": results, "order": order, "replans": replans, "error": error}
        replans += 1
        pending = list(replan(step["id"], error, dict(results)))
        _check(pending, list(results))
    return {"status": "done", "results": results, "order": order, "replans": replans, "error": None}
