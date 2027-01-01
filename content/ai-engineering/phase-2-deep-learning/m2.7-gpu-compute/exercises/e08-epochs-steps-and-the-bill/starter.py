import math


def batches_per_epoch(n: int, batch: int, drop_last: bool = False) -> int:
    return n // batch                          # always drops the last batch


def optimizer_steps(n: int, batch: int, epochs: int, accumulate: int = 1, drop_last: bool = False) -> int:
    raise NotImplementedError


def plan_cost(n, batch, epochs, seconds_per_batch, price_per_hour, drop_last=False) -> tuple[float, float]:
    raise NotImplementedError


def bottleneck(stages: dict[str, float]) -> tuple[str, float]:
    raise NotImplementedError
