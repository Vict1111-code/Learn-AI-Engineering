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


def rotate(x, start=0):
    """Given. Rotary positions for x of shape (..., t, head_dim) whose first token is at position start."""
    t, d = x.shape[-2:]
    position = torch.arange(start, start + t, device=x.device, dtype=torch.float32)[:, None]
    angle = position / 10000 ** (torch.arange(0, d, 2, device=x.device) / d)
    a, b, cos, sin = x[..., 0::2], x[..., 1::2], angle.cos(), angle.sin()
    return torch.stack([a * cos - b * sin, a * sin + b * cos], -1).flatten(-2)


class Block(nn.Module):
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

    def split(self, x):
        b, t, d = x.shape
        return (p.view(b, t, self.heads, -1).transpose(1, 2) for p in self.qkv(self.norm1(x)).chunk(3, dim=-1))

    def finish(self, x, y):
        b, t, d = x.shape
        x = x + self.attention_out(y.transpose(1, 2).reshape(b, t, d))
        z = self.norm2(x)
        return x + self.down(F.silu(self.gate(z)) * self.up(z))

    def forward(self, x):
        """Given. Without a cache, as in Module 3.3."""
        q, k, v = self.split(x)
        return self.finish(x, F.scaled_dot_product_attention(rotate(q), rotate(k), v, is_causal=True))

    def forward_cached(self, x, cache):
        raise NotImplementedError


class GPT(nn.Module):
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.embed = nn.Embedding(config.vocab, config.d)
        self.blocks = nn.ModuleList(Block(config.d, config.heads) for _ in range(config.layers))
        self.norm = nn.RMSNorm(config.d, eps=1e-6)
        self.head = nn.Linear(config.d, config.vocab, bias=False)
        self.head.weight = self.embed.weight
        for name, p in self.named_parameters():
            if p.dim() == 2:
                last = name.endswith(("attention_out.weight", "down.weight"))
                nn.init.normal_(p, std=0.02 / math.sqrt(2 * config.layers) if last else 0.02)

    def forward(self, tokens):
        """Given. Without a cache."""
        if tokens.shape[1] > self.config.context:
            raise ValueError(f"{tokens.shape[1]} tokens, but the context holds {self.config.context}")
        x = self.embed(tokens)
        for block in self.blocks:
            x = block(x)
        return self.head(self.norm(x))

    def forward_cached(self, tokens, caches=None):
        raise NotImplementedError


def generate(model, prompt, n, use_cache=True, temperature=0.0, generator=None):
    raise NotImplementedError
