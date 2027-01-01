def run_plan(plan, tools, replan, max_replans=1):
    # Runs the steps in list order and ignores needs, checks and failures.
    results, order = {}, []
    for step in plan:
        results[step["id"]] = tools[step["tool"]](**step["args"])
        order.append(step["id"])
    return {"status": "done", "results": results, "order": order, "replans": 0, "error": None}
