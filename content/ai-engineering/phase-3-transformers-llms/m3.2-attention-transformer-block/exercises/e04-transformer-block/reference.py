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
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(d))

    def forward(self, x):
        return x / (x.pow(2).mean(-1, keepdim=True) + self.eps).sqrt() * self.weight


def hidden_size(d, multiple=8):
    return -(-(8 * d) // (3 * multiple)) * multiple


class FeedForward(nn.Module):
    def __init__(self, d, hidden):
        super().__init__()
        self.gate = nn.Linear(d, hidden, bias=False)
        self.up = nn.Linear(d, hidden, bias=False)
        self.down = nn.Linear(hidden, d, bias=False)

    def forward(self, x):
        return self.down(F.silu(self.gate(x)) * self.up(x))


class Block(nn.Module):
    def __init__(self, d, heads):
        super().__init__()
        self.norm1, self.attention = RMSNorm(d), CausalAttention(d, heads)
        self.norm2, self.feed_forward = RMSNorm(d), FeedForward(d, hidden_size(d))

    def forward(self, x):
        x = x + self.attention(self.norm1(x))
        return x + self.feed_forward(self.norm2(x))


def parameters_of_block(d):
    return 4 * d * d + 3 * d * hidden_size(d) + 2 * d


def trace(block, x):
    steps = [("input", x)]
    n1 = block.norm1(x)
    a = block.attention(n1)
    middle = x + a
    n2 = block.norm2(middle)
    gate, up = block.feed_forward.gate(n2), block.feed_forward.up(n2)
    down = block.feed_forward.down(F.silu(gate) * up)
    steps += [("norm1", n1), ("attention", a), ("after attention", middle), ("norm2", n2),
              ("gate", gate), ("up", up), ("down", down), ("output", middle + down)]
    return [(name, tuple(t.shape)) for name, t in steps]
