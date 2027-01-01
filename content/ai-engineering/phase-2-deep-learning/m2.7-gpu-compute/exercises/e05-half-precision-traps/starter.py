import numpy as np


def lost_to_underflow(grads, scale: float = 1.0) -> float:
    raise NotImplementedError


def overflows(grads, scale: float) -> bool:
    return False


def largest_safe_scale(grads, max_power: int = 24):
    raise NotImplementedError


def update_survives(w, update) -> float:
    raise NotImplementedError
