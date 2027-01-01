SECRET_WORDS = ("KEY", "SECRET", "TOKEN", "PASSWORD")


def _jobs(workflow):
    return workflow.get("jobs") or {}


def job_order(workflow: dict) -> list:
    jobs = _jobs(workflow)
    needs = {name: list(job.get("needs") or []) for name, job in jobs.items()}
    for name, wanted in needs.items():
        for w in wanted:
            if w not in jobs:
                raise ValueError(f"unknown job: {name} needs {w}")
    done, order = set(), []
    while len(order) < len(jobs):
        ready = sorted(n for n in jobs if n not in done and all(w in done for w in needs[n]))
        if not ready:
            raise ValueError("jobs form a cycle")
        order.append(ready[0])
        done.add(ready[0])
    return order


def _runs(job, word):
    return any(word in (step.get("run") or "") for step in job.get("steps") or [])


def _ancestors(jobs, name):
    seen, todo = set(), list(jobs[name].get("needs") or [])
    while todo:
        n = todo.pop()
        if n not in seen:
            seen.add(n)
            todo.extend(jobs[n].get("needs") or [])
    return seen


def check_workflow(workflow: dict) -> list:
    problems = []
    on = workflow.get("on") or []
    if isinstance(on, (str, dict)):
        on = [on] if isinstance(on, str) else list(on)
    for trigger in ("push", "pull_request"):
        if trigger not in on:
            problems.append(f"missing trigger: {trigger}")
    jobs = _jobs(workflow)
    testers = {n for n, j in jobs.items() if _runs(j, "pytest")}
    scanners = {n for n, j in jobs.items() if _runs(j, "scan_secrets")}
    if not testers:
        problems.append("no job runs the tests")
    if not scanners:
        problems.append("no job scans for secrets")
    for name, job in jobs.items():
        for var, value in (job.get("env") or {}).items():
            if any(w in var.upper() for w in SECRET_WORDS) and not str(value).startswith("${{ secrets."):
                problems.append(f"job {name} has a plain secret: {var}")
    graph_ok = True
    for name, job in jobs.items():
        for w in job.get("needs") or []:
            if w not in jobs:
                problems.append(f"unknown job: {name} needs {w}")
                graph_ok = False
    if graph_ok:
        try:
            job_order(workflow)
        except ValueError:
            problems.append("jobs form a cycle")
            graph_ok = False
    if graph_ok:
        for name, job in jobs.items():
            if not name.startswith("deploy"):
                continue
            before = _ancestors(jobs, name)
            if not before & testers:
                problems.append(f"deploy job {name} does not wait for the tests")
            if not before & scanners:
                problems.append(f"deploy job {name} does not wait for the secret scan")
            if "refs/heads/main" not in (job.get("if") or ""):
                problems.append(f"deploy job {name} can run on any branch")
    return sorted(problems)
