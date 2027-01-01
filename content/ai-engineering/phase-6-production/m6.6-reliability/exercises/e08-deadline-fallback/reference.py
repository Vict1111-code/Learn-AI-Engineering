def timeouts(deadline, chain, margin=0.1):
    out, left = [], deadline
    for name, limit in chain:
        t = round(min(limit, left - margin), 3)
        if t <= 0:
            break
        out.append((name, t))
        left -= t
    return out


def attempt(fn, timeout):
    status, seconds = fn(timeout)
    if seconds > timeout:
        return "timeout", timeout
    return status, seconds


def answer(deadline, providers, margin=0.1):
    used, tried = 0.0, []
    for name, limit, fn in providers:
        t = round(min(limit, deadline - used - margin), 3)
        if t <= 0:
            break
        status, seconds = attempt(fn, t)
        used += seconds
        tried.append((name, status))
        if status == "ok":
            return {"by": name, "elapsed": round(used, 3), "tried": tried}
    return {"by": None, "elapsed": round(used, 3), "tried": tried}
