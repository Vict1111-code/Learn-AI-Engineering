import numpy as np


def token_losses(logprobs, labels):
    """(rows, t): -log p(label) where the label counts, 0.0 where it is -1."""
    raise NotImplementedError


def mean_over_tokens(losses, labels):
    raise NotImplementedError


def mean_over_examples(losses, labels):
    raise NotImplementedError


def weights(labels):
    raise NotImplementedError
