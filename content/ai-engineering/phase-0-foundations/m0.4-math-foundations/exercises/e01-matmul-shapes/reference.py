import numpy as np


def matmul_shape(a_shape: tuple, b_shape: tuple) -> tuple:
    if len(a_shape) != 2 or len(b_shape) != 2:
        raise ValueError("only 2-D shapes supported")
    if a_shape[1] != b_shape[0]:
        raise ValueError(f"cannot multiply {a_shape} by {b_shape}")
    return (a_shape[0], b_shape[1])


def linear_layer(X: np.ndarray, W: np.ndarray, b: np.ndarray) -> np.ndarray:
    X, W, b = np.asarray(X), np.asarray(W), np.asarray(b)
    matmul_shape(X.shape, W.shape)
    if b.shape != (W.shape[1],):
        raise ValueError(f"bias must have shape ({W.shape[1]},), got {b.shape}")
    return X @ W + b
