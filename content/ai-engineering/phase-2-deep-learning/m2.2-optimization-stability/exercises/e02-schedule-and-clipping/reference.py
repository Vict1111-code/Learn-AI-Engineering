import numpy as np


def lr_at(step, max_lr, warmup, total, min_lr=0.0):
    if warmup >= total:
        raise ValueError("warmup must be shorter than the whole run")
    if step < warmup:
        return max_lr * (step + 1) / warmup
    if step >= total:
        return min_lr
    x = (step - warmup) / (total - warmup)
    return float(min_lr + 0.5 * (max_lr - min_lr) * (1 + np.cos(np.pi * x)))


def clip_by_norm(grads, max_norm):
    norm = float(np.sqrt(sum((g ** 2).sum() for g in grads.values())))
    if not np.isfinite(norm):
        raise ValueError(f"gradient norm is {norm}: skip this step and look at the batch")
    scale = max_norm / norm if norm > max_norm else 1.0
    return {k: g * scale for k, g in grads.items()}, norm
