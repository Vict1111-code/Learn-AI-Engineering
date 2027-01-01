import numpy as np


def gd_history(x, y, lr: float, steps: int) -> list:
    raise NotImplementedError


def diagnose(losses: list, tol: float = 1e-3) -> str:
    return "converged"


def best_rate(x, y, rates: list, steps: int) -> float:
    raise NotImplementedError
