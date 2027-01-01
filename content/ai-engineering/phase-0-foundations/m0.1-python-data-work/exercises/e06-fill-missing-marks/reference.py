import numpy as np


def add_report_column(marks: np.ndarray) -> np.ndarray:
    marks = np.asarray(marks, dtype=float)
    if marks.ndim != 2 or marks.shape[1] != 2:
        raise ValueError(f"expected shape (n, 2), got {marks.shape}")
    report = np.where(np.isnan(marks[:, 0]), marks[:, 1], marks[:, 0])
    return np.column_stack([marks, report])


def count_still_missing(marks: np.ndarray) -> int:
    return int(np.isnan(add_report_column(marks)[:, 2]).sum())
