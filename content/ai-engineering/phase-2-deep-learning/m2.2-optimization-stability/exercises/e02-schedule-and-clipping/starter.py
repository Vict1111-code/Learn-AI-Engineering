import numpy as np


def lr_at(step, max_lr, warmup, total, min_lr=0.0):
    raise NotImplementedError


def clip_by_norm(grads, max_norm):
    raise NotImplementedError
