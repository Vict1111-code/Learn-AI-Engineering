import torch
import torch.nn.functional as F
from torch import nn


class SkipGram(nn.Module):
    def __init__(self, vocab, dim):
        super().__init__()
        self.centre, self.context = nn.Embedding(vocab, dim), nn.Embedding(vocab, dim)
        nn.init.uniform_(self.centre.weight, -0.5 / dim, 0.5 / dim)
        nn.init.zeros_(self.context.weight)

    def forward(self, c, pos, neg):
        c = self.centre(c)                                                 # (B, D)
        good = (c * self.context(pos)).sum(dim=1)                          # (B,)
        bad = torch.einsum("bd,bkd->bk", c, self.context(neg))             # (B, K)
        return -(F.logsigmoid(good) + F.logsigmoid(-bad).sum(dim=1)).mean()


def subsample_mask(ids, counts, t, generator):
    keep = (t * counts.sum() / counts.clamp(min=1)).sqrt().clamp(max=1)
    return torch.rand(len(ids), generator=generator) < keep[ids]


def train_skipgram(pairs, counts, dim, steps, batch=256, k=5, lr=0.01, seed=0):
    torch.manual_seed(seed)
    model = SkipGram(len(counts), dim)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    noise = counts.float() ** 0.75
    for _ in range(steps):
        rows = pairs[torch.randint(0, len(pairs), (batch,))]
        neg = torch.multinomial(noise, batch * k, replacement=True).view(batch, k)
        optimizer.zero_grad()
        model(rows[:, 0], rows[:, 1], neg).backward()
        optimizer.step()
    return F.normalize(model.centre.weight.detach(), dim=1)
