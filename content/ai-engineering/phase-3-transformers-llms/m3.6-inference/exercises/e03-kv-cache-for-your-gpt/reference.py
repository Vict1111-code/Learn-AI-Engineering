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
        q, k, v = self.split(x)
        past = 0 if cache is None else cache[0].shape[2]
        q, k = rotate(q, past), rotate(k, past)
        if cache is not None:
            k, v = torch.cat([cache[0], k], dim=2), torch.cat([cache[1], v], dim=2)
        n = x.shape[1]
        allowed = torch.arange(past + n, device=x.device)[None, :] <= past + torch.arange(n, device=x.device)[:, None]
        y = F.scaled_dot_product_attention(q, k, v, attn_mask=allowed)
        return self.finish(x, y), (k, v)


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
        past = 0 if caches is None else caches[0][0].shape[2]
        if past + tokens.shape[1] > self.config.context:
            raise ValueError(f"{past} stored and {tokens.shape[1]} new tokens, but the context holds {self.config.context}")
        x, new = self.embed(tokens), []
        for i, block in enumerate(self.blocks):
            x, c = block.forward_cached(x, None if caches is None else caches[i])
            new.append(c)
        return self.head(self.norm(x)), new


def _pick(scores, temperature, generator):
    if temperature == 0:
        return int(scores.argmax())
    return int(torch.multinomial((scores / temperature).softmax(-1), 1, generator=generator))


@torch.no_grad()
def generate(model, prompt, n, use_cache=True, temperature=0.0, generator=None):
    out = list(prompt)
    if not use_cache:
        for _ in range(n):
            out.append(_pick(model(torch.tensor([out]))[0, -1], temperature, generator))
        return out
    logits, caches = model.forward_cached(torch.tensor([out]))
    for i in range(n):
        out.append(_pick(logits[0, -1], temperature, generator))
        if i < n - 1:
            logits, caches = model.forward_cached(torch.tensor([[out[-1]]]), caches)
    return out
