import math
from dataclasses import dataclass

import torch
import torch.nn.functional as F
from torch import nn


@dataclass
class Config:
    vocab: int = 512
    context: int = 64
    d: int = 48
    heads: int = 4
    layers: int = 3


class Block(nn.Module):
    """Given: your block from Module 3.2, with rotary positions."""

    def __init__(self, d, heads):
        super().__init__()
        hidden = -(-8 * d // 24) * 8
        self.heads = heads
        self.norm1, self.norm2 = nn.RMSNorm(d, eps=1e-6), nn.RMSNorm(d, eps=1e-6)
        self.qkv = nn.Linear(d, 3 * d, bias=False)
        self.attention_out = nn.Linear(d, d, bias=False)
        self.gate = nn.Linear(d, hidden, bias=False)
        self.up = nn.Linear(d, hidden, bias=False)
        self.down = nn.Linear(hidden, d, bias=False)

    @staticmethod
    def rotate(x):
        t, d = x.shape[-2:]
        angle = torch.arange(t, device=x.device)[:, None] / 10000 ** (torch.arange(0, d, 2, device=x.device) / d)
        a, b, cos, sin = x[..., 0::2], x[..., 1::2], angle.cos(), angle.sin()
        return torch.stack([a * cos - b * sin, a * sin + b * cos], -1).flatten(-2)

    def forward(self, x):
        b, t, d = x.shape
        q, k, v = (p.view(b, t, self.heads, -1).transpose(1, 2) for p in self.qkv(self.norm1(x)).chunk(3, dim=-1))
        y = F.scaled_dot_product_attention(self.rotate(q), self.rotate(k), v, is_causal=True)
        x = x + self.attention_out(y.transpose(1, 2).reshape(b, t, d))
        z = self.norm2(x)
        return x + self.down(F.silu(self.gate(z)) * self.up(z))


class GPT(nn.Module):
    def __init__(self, config):
        super().__init__()
        raise NotImplementedError

    def forward(self, tokens, targets=None):
        raise NotImplementedError


def count(config):
    raise NotImplementedError
