import math


def batches_per_epoch(n: int, batch: int, drop_last: bool = False) -> int:
    return n // batch if drop_last else math.ceil(n / batch)


def optimizer_steps(n: int, batch: int, epochs: int, accumulate: int = 1, drop_last: bool = False) -> int:
    return epochs * math.ceil(batches_per_epoch(n, batch, drop_last) / accumulate)


def plan_cost(n, batch, epochs, seconds_per_batch, price_per_hour, drop_last=False) -> tuple[float, float]:
    hours = epochs * batches_per_epoch(n, batch, drop_last) * seconds_per_batch / 3600
    return hours, hours * price_per_hour


def bottleneck(stages: dict[str, float]) -> tuple[str, float]:
    total = sum(stages.values())
    name = max(stages, key=stages.get)          # max keeps the first of equal values
    return name, stages[name] / total
