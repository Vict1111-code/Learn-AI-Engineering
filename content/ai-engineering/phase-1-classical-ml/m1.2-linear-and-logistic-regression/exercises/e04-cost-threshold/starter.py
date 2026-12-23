import numpy as np


def expected_cost(y_true, p, t, cost_fp, cost_fn) -> float:
    raise NotImplementedError


def best_threshold(y_true, p, cost_fp, cost_fn):
    raise NotImplementedError
