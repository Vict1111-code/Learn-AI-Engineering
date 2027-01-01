import math


def desired_replicas(current, utilization, target, min_r, max_r, tolerance=0.1):
    raise NotImplementedError


def simulate(load, capacity, target, start, min_r, max_r, cold_start, cooldown):
    """A first try: as if new replicas were ready at once and never needed a cooldown."""
    history = []
    ready = start
    for demand in load:
        ready = max(min_r, min(max_r, math.ceil(demand / (capacity * target))))
        history.append(ready)
    return {"ready": history, "overloaded_steps": 0, "replica_steps": sum(history)}
