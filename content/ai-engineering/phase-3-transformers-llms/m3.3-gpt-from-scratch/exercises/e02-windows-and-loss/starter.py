import numpy as np


def random_batch(data, context, batch, rng):
    raise NotImplementedError


def all_windows(data, context):
    raise NotImplementedError


def cross_entropy(logits, y):
    raise NotImplementedError


def bits_per_character(loss, tokens, characters):
    raise NotImplementedError


def perplexity(loss):
    raise NotImplementedError
