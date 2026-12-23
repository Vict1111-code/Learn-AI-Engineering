import torch
from torch import nn


def split_heads(x, heads):
    raise NotImplementedError


def merge_heads(x):
    raise NotImplementedError


class MultiHeadAttention(nn.Module):
    def __init__(self, d, heads):
        super().__init__()
        raise NotImplementedError

    def forward(self, x, causal=False, return_weights=False):
        raise NotImplementedError


def copy_weights(mine, theirs):
    raise NotImplementedError
