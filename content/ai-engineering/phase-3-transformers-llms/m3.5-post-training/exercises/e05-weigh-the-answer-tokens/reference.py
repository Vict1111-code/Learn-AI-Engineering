import numpy as np


def token_losses(logprobs, labels):
    logprobs = np.asarray(logprobs, float)
    labels = np.asarray(labels)
    counted = labels >= 0
    safe = np.where(counted, labels, 0)
    picked = np.take_along_axis(logprobs, safe[..., None], axis=-1)[..., 0]
    return np.where(counted, -picked, 0.0)


def mean_over_tokens(losses, labels):
    counted = np.asarray(labels) >= 0
    if not counted.any():
        raise ValueError("no token counts in this batch")
    return float(np.asarray(losses, float)[counted].sum() / counted.sum())


def mean_over_examples(losses, labels):
    losses = np.asarray(losses, float)
    counted = np.asarray(labels) >= 0
    means = [losses[r][counted[r]].mean() for r in range(len(losses)) if counted[r].any()]
    if not means:
        raise ValueError("no token counts in this batch")
    return float(np.mean(means))


def weights(labels):
    counts = (np.asarray(labels) >= 0).sum(axis=1)
    total = int(counts.sum())
    if total == 0:
        raise ValueError("no token counts in this batch")
    return [int(c) / total for c in counts]
