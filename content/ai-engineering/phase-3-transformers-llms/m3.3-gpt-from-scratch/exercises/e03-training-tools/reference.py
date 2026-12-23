import math

import torch
from torch import nn


def learning_rate(step, steps, top, warmup, low=0.1):
    if step < warmup:
        return top * (step + 1) / warmup
    if step >= steps:
        return top * low
    progress = (step - warmup) / (steps - warmup)
    return top * (low + (1 - low) * 0.5 * (1 + math.cos(math.pi * progress)))


def parameter_groups(model, decay):
    parameters = list(model.parameters())               # lists a shared parameter once
    return [{"params": [p for p in parameters if p.dim() >= 2], "weight_decay": decay},
            {"params": [p for p in parameters if p.dim() < 2], "weight_decay": 0.0}]


def accumulated_step(model, optimizer, batches, clip=1.0):
    optimizer.zero_grad(set_to_none=True)
    total = 0.0
    for x, y in batches:
        loss = model(x, y)[1] / len(batches)
        loss.backward()
        total += loss.item()
    length = nn.utils.clip_grad_norm_(model.parameters(), clip).item()
    optimizer.step()
    return total, length


@torch.no_grad()
def evaluate(model, x, y, batch=32):
    before = model.training
    model.eval()
    total = sum(model(a, b)[1].item() * len(a) for a, b in zip(x.split(batch), y.split(batch)))
    model.train(before)
    return total / len(x)


def memorize(model, x, y, steps=200, lr=3e-3):
    optimizer = torch.optim.AdamW(model.parameters(), lr)
    for _ in range(steps):
        loss, _ = accumulated_step(model, optimizer, [(x, y)])
    return loss
