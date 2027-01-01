import numpy as np


def quantize_rows(w):
    """A first try: one scale for the whole matrix."""
    w = np.asarray(w, dtype=np.float32)
    scale = np.float32(np.abs(w).max() / 127)
    q = np.round(w / scale).astype(np.int8)
    return q, np.full(w.shape[0], scale, dtype=np.float32)


def dequantize_rows(q, scales):
    raise NotImplementedError


def memory_report(w):
    raise NotImplementedError


def output_error(w, x):
    raise NotImplementedError
