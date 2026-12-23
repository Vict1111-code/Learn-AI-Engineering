import numpy as np


def _check(data, context):
    if len(data) < context + 1:
        raise ValueError(f"{len(data)} tokens are too few for a window of {context}")


def random_batch(data, context, batch, rng):
    _check(data, context)
    starts = rng.integers(0, len(data) - context, size=batch)
    index = starts[:, None] + np.arange(context)
    return data[index], data[index + 1]


def all_windows(data, context):
    _check(data, context)
    n = (len(data) - 1) // context
    return data[:n * context].reshape(n, context), data[1:n * context + 1].reshape(n, context)


def cross_entropy(logits, y):
    logits = np.asarray(logits, dtype=float)
    shifted = logits - logits.max(axis=-1, keepdims=True)
    log_p = shifted - np.log(np.exp(shifted).sum(axis=-1, keepdims=True))
    return float(-np.take_along_axis(log_p, np.asarray(y)[..., None], axis=-1).mean())


def bits_per_character(loss, tokens, characters):
    return loss * tokens / characters / np.log(2)


def perplexity(loss):
    return float(np.exp(loss))
