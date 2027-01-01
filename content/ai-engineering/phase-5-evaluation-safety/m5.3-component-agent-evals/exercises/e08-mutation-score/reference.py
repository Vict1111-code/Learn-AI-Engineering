def run_suite(agent, tasks, checks):
    failures = {name: [] for name in checks}
    for task in tasks:
        state = agent(task)
        for name, check in checks.items():
            if not check(task, state):
                failures[name].append(task["id"])
    return failures


def mutation_report(agent, mutants, tasks, checks):
    base = run_suite(agent, tasks, checks)
    broken = sorted(name for name, ids in base.items() if ids)
    if broken:
        raise ValueError(f"the suite fails on the correct agent: {broken}")
    killed, survivors = {}, []
    for name in sorted(mutants):
        result = run_suite(mutants[name], tasks, checks)
        caught = sorted(c for c, ids in result.items() if ids)
        if caught:
            killed[name] = caught
        else:
            survivors.append(name)
    score = round(len(killed) / len(mutants), 4) if mutants else 0.0
    return {"killed": killed, "survivors": survivors, "score": score}


def idle_checks(report, checks):
    used = {c for caught in report["killed"].values() for c in caught}
    return sorted(c for c in checks if c not in used)
