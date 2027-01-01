import numpy as np


def layer_norm(x, gamma, beta, eps=1e-5):
    raise NotImplementedError


def rms_norm(x, weight, eps=1e-6):
    raise NotImplementedError


def pre_norm_block(x, attention, feed_forward, norm1, norm2):
    raise NotImplementedError


def shape_trace(batch, tokens, d, heads, hidden):
    raise NotImplementedError


def block_parameters(d, hidden, bias=True, norm="layer"):
    raise NotImplementedError
