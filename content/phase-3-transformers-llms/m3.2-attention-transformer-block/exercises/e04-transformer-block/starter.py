import torch
import torch.nn.functional as F
from torch import nn


class CausalAttention(nn.Module):
    """Given: your layer from E02, with PyTorch's fast version of the attention itself."""

    def __init__(self, d, heads):
        super().__init__()
        self.heads = heads
        self.qkv = nn.Linear(d, 3 * d, bias=False)
        self.out = nn.Linear(d, d, bias=False)

    def forward(self, x):
        b, t, d = x.shape
        q, k, v = (p.view(b, t, self.heads, -1).transpose(1, 2) for p in self.qkv(x).chunk(3, dim=-1))
        y = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        return self.out(y.transpose(1, 2).reshape(b, t, d))


class RMSNorm(nn.Module):
    def __init__(self, d, eps=1e-6):
        super().__init__()
        raise NotImplementedError

    def forward(self, x):
        raise NotImplementedError


def hidden_size(d, multiple=8):
    raise NotImplementedError


class FeedForward(nn.Module):
    def __init__(self, d, hidden):
        super().__init__()
        raise NotImplementedError

    def forward(self, x):
        raise NotImplementedError


class Block(nn.Module):
    def __init__(self, d, heads):
        super().__init__()
        raise NotImplementedError

    def forward(self, x):
        raise NotImplementedError


def parameters_of_block(d):
    raise NotImplementedError


def trace(block, x):
    raise NotImplementedError
