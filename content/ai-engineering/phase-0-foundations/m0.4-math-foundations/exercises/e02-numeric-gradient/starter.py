import numpy as np


def numeric_grad(f, x: np.ndarray, eps: float = 1e-5) -> np.ndarray:
    raise NotImplementedError


def grad_check(f, grad_f, x: np.ndarray, tol: float = 1e-6) -> bool:
    raise NotImplementedError
