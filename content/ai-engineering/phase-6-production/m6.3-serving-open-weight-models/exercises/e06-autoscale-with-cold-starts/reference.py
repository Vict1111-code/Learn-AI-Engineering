import math


def desired_replicas(current, utilization, target, min_r, max_r, tolerance=0.1):
    if abs(utilization / target - 1) <= tolerance:
        want = current
    else:
        want = math.ceil(current * utilization / target - 1e-9)
    return max(min_r, min(max_r, want))


def simulate(load, capacity, target, start, min_r, max_r, cold_start, cooldown):
    ready, pending, low = start, [], 0
    history, overloaded = [], 0
    for t, demand in enumerate(load):
        ready += sum(1 for at in pending if at == t)
        pending = [at for at in pending if at != t]
        history.append(ready)
        if demand > ready * capacity:
            overloaded += 1
        total = ready + len(pending)
        want = desired_replicas(total, demand / (total * capacity), target, min_r, max_r)
        if want > total:
            pending += [t + cold_start] * (want - total)
            low = 0
        elif want < total:
            low += 1
            if low >= cooldown:
                ready = max(want, ready - (total - want))
                low = 0
        else:
            low = 0
    return {"ready": history, "overloaded_steps": overloaded, "replica_steps": sum(history)}
