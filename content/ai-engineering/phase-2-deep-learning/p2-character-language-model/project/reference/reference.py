"""Reference solution for Project 2. Not shown to learners. Same commands as the brief asks for.

    python reference.py --model transformer --steps 3000 --seed 0 --out checkpoints/transformer.pt
"""
import argparse
import math
import time

import torch
import torch.nn.functional as F
from torch import nn

from data import CHARS, decode, encode, load

V = len(CHARS)


class Bigram(nn.Module):
    config = {}

    def __init__(self):
        super().__init__()
        self.table = nn.Embedding(V, V)
        nn.init.zeros_(self.table.weight)

    def forward(self, x):
        return self.table(x)


class MLP(nn.Module):
    config = {"context": 12, "dim": 24, "hidden": 256}

    def __init__(self, context, dim, hidden):
        super().__init__()
        self.context = context
        self.embed = nn.Embedding(V + 1, dim)                        # one extra row: "nothing here yet"
        self.net = nn.Sequential(nn.Linear(context * dim, hidden), nn.GELU(), nn.Linear(hidden, hidden), nn.GELU(), nn.Linear(hidden, V))

    def forward(self, x):
        padded = F.pad(x, (self.context - 1, 0), value=V)            # position t sees x[t-context+1 .. t]
        return self.net(self.embed(padded.unfold(1, self.context, 1)).flatten(2))


class Block(nn.Module):
    def __init__(self, dim, heads, dropout):
        super().__init__()
        self.heads = heads
        self.norm1, self.norm2 = nn.LayerNorm(dim), nn.LayerNorm(dim)
        self.qkv, self.out = nn.Linear(dim, 3 * dim), nn.Linear(dim, dim)
        self.mlp = nn.Sequential(nn.Linear(dim, 4 * dim), nn.GELU(), nn.Linear(4 * dim, dim))
        self.drop = nn.Dropout(dropout)

    def forward(self, x):
        B, T, D = x.shape
        q, k, v = self.qkv(self.norm1(x)).view(B, T, 3, self.heads, D // self.heads).permute(2, 0, 3, 1, 4)
        a = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        x = x + self.drop(self.out(a.transpose(1, 2).reshape(B, T, D)))
        return x + self.drop(self.mlp(self.norm2(x)))


class Transformer(nn.Module):
    config = {"context": 64, "dim": 128, "heads": 4, "layers": 4, "dropout": 0.05}

    def __init__(self, context, dim, heads, layers, dropout):
        super().__init__()
        self.context = context
        self.token, self.position = nn.Embedding(V, dim), nn.Embedding(context, dim)
        self.blocks = nn.Sequential(*[Block(dim, heads, dropout) for _ in range(layers)])
        self.norm, self.head = nn.LayerNorm(dim), nn.Linear(dim, V)
        for m in self.modules():
            if isinstance(m, (nn.Linear, nn.Embedding)):
                nn.init.normal_(m.weight, std=0.02)

    def forward(self, x):
        return self.head(self.norm(self.blocks(self.token(x) + self.position.weight[:x.shape[1]])))


MODELS = {"bigram": Bigram, "mlp": MLP, "transformer": Transformer}
SETTINGS = {"bigram": (0.05, 0.0), "mlp": (0.002, 0.01), "transformer": (0.002, 0.05)}      # learning rate, weight decay


def batch(data, T, B, g):
    i = torch.randint(0, len(data) - T, (B,), generator=g)[:, None] + torch.arange(T + 1)
    return data[i][:, :-1], data[i][:, 1:]


@torch.no_grad()
def loss_on(model, data, T=64):
    model.eval()
    n = (len(data) - 1) // T
    x, y = data[:n * T].view(n, T), data[1:n * T + 1].view(n, T)
    total = sum(F.cross_entropy(model(a).flatten(0, 1), b.flatten(), reduction="sum").item() for a, b in zip(x.split(64), y.split(64)))
    model.train()
    return total / (n * T)


def train(name, steps, seed, log=True):
    torch.manual_seed(seed)
    g = torch.Generator().manual_seed(seed)
    train_data, val_data, _ = load()
    model = MODELS[name](**MODELS[name].config)
    lr, decay = SETTINGS[name]
    groups = [{"params": [p for p in model.parameters() if p.dim() >= 2], "weight_decay": decay},
              {"params": [p for p in model.parameters() if p.dim() < 2], "weight_decay": 0.0}]
    optimizer = torch.optim.AdamW(groups, lr=lr, betas=(0.9, 0.99))
    warm, start = max(1, steps // 20), time.time()
    schedule = torch.optim.lr_scheduler.LambdaLR(
        optimizer, lambda s: min((s + 1) / warm, 0.05 + 0.95 * 0.5 * (1 + math.cos(math.pi * min(1, s / steps)))))
    for step in range(1, steps + 1):
        x, y = batch(train_data, 64, 32, g)
        loss = F.cross_entropy(model(x).flatten(0, 1), y.flatten())
        optimizer.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
        schedule.step()
        if log and (step % max(1, steps // 6) == 0):
            print(f"{name} step {step} train {loss.item():.3f} val {loss_on(model, val_data):.4f} {time.time() - start:.0f}s", flush=True)
    model.eval()
    return model


def load_model(path):
    ck = torch.load(path, map_location="cpu", weights_only=True)
    model = MODELS[ck["name"]](**ck["config"])
    model.load_state_dict(ck["state"])
    return model.eval()


@torch.no_grad()
def sample(model, prompt, n, temperature, seed):
    g, ids = torch.Generator().manual_seed(seed), encode(prompt)[None]
    for _ in range(n):
        last = model(ids[:, -64:])[0, -1]
        new = last.argmax()[None] if temperature == 0 else torch.multinomial((last / temperature).softmax(0), 1, generator=g)
        ids = torch.cat([ids, new[None]], dim=1)
    return decode(ids[0])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--model", choices=MODELS, required=True)
    p.add_argument("--steps", type=int, default=3000)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    m = train(a.model, a.steps, a.seed)
    torch.save({"name": a.model, "config": MODELS[a.model].config, "state": m.state_dict()}, a.out)
    print(a.model, sum(q.numel() for q in m.parameters()), "parameters, test loss", round(loss_on(m, load()[2]), 4))
