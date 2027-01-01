import numpy as np


def quantize_rows(w):
    """Symmetric int8 with one scale per row."""
    w = np.asarray(w, dtype=np.float32)
    peak = np.abs(w).max(axis=1)
    scales = np.where(peak > 0, peak / 127, 1.0).astype(np.float32)
    q = np.clip(np.round(w / scales[:, None]), -127, 127).astype(np.int8)
    return q, scales


def dequantize_rows(q, scales):
    return (q.astype(np.float32) * scales[:, None]).astype(np.float32)


def memory_report(w):
    w = np.asarray(w, dtype=np.float32)
    q, scales = quantize_rows(w)
    return {"float32": int(w.nbytes), "float16": int(w.astype(np.float16).nbytes),
            "int8": int(q.nbytes + scales.nbytes)}


def output_error(w, x):
    """Relative error of w @ x after an int8 round trip of w."""
    w = np.asarray(w, dtype=np.float32)
    x = np.asarray(x, dtype=np.float32)
    y = w @ x
    y_hat = dequantize_rows(*quantize_rows(w)) @ x
    norm = float(np.linalg.norm(y))
    return round(float(np.linalg.norm(y - y_hat)) / norm, 6) if norm else 0.0
