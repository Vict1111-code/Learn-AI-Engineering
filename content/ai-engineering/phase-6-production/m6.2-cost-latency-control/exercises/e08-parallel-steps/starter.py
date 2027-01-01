def schedule(steps):
    """Every step waits for the one before it, as in the first version of the code."""
    start, t = {}, 0
    for name, s in steps.items():
        start[name] = t
        t += s["ms"]
    return start


def total_ms(steps):
    raise NotImplementedError


def sequential_ms(steps):
    return sum(s["ms"] for s in steps.values())


def critical_path(steps):
    raise NotImplementedError


def first_token_ms(steps, model_step, ttft_ms):
    raise NotImplementedError
