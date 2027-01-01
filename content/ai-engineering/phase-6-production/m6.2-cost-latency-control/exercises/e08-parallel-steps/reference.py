def order(steps):
    """The step names in an order where every step comes after the steps it waits for."""
    for name, s in steps.items():
        for dep in s["after"]:
            if dep not in steps:
                raise ValueError(f"{name} waits for an unknown step {dep}")
    done, out = set(), []
    while len(out) < len(steps):
        ready = sorted(n for n, s in steps.items() if n not in done and all(d in done for d in s["after"]))
        if not ready:
            raise ValueError("the steps wait for each other in a circle")
        out.extend(ready)
        done.update(ready)
    return out


def schedule(steps):
    start = {}
    for name in order(steps):
        start[name] = max((start[d] + steps[d]["ms"] for d in steps[name]["after"]), default=0)
    return start


def total_ms(steps):
    start = schedule(steps)
    return max((start[n] + steps[n]["ms"] for n in steps), default=0)


def sequential_ms(steps):
    return sum(s["ms"] for s in steps.values())


def critical_path(steps):
    if not steps:
        return []
    start = schedule(steps)
    end = {n: start[n] + steps[n]["ms"] for n in steps}
    last = min(n for n in steps if end[n] == max(end.values()))
    path = [last]
    while steps[path[-1]]["after"]:
        s = path[-1]
        path.append(min(d for d in steps[s]["after"] if end[d] == start[s]))
    return path[::-1]


def first_token_ms(steps, model_step, ttft_ms):
    return schedule(steps)[model_step] + ttft_ms
