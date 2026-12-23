import math

import torch
import torch.nn.functional as F
from torch import nn

START, NAMES, FILLERS, VERBS = 0, range(1, 9), range(9, 19), range(19, 23)
VOCAB = 23
# Surprise in one sentence: the name, how many fillers (2 bits), one filler on average, the verb. The end is certain.
FLOOR = (math.log(8) + 2 * math.log(2) + math.log(10) + math.log(4)) / 5       # about 1.431 nats per token


def make_text(sentences, seed):
    g = torch.Generator().manual_seed(seed)
    draw = lambda n: int(torch.randint(n, (1,), generator=g))
    out = []
    for _ in range(sentences):
        name = NAMES[draw(8)]
        out += [START, name]
        while draw(2):
            out.append(FILLERS[draw(10)])
        out += [VERBS[draw(4)], name]
    return torch.tensor(out)


class Model(nn.Module):
    def __init__(self, context, d=48, heads=4, layers=2):
        super().__init__()
        self.context = context
        self.embed, self.place = nn.Embedding(VOCAB, d), nn.Embedding(context, d)
        layer = nn.TransformerEncoderLayer(d, heads, 4 * d, dropout=0.0, activation="gelu", batch_first=True, norm_first=True)
        self.layers = nn.TransformerEncoder(layer, layers, enable_nested_tensor=False)
        self.norm, self.head = nn.LayerNorm(d), nn.Linear(d, VOCAB)

    def forward(self, x):
        t = x.shape[1]
        future = torch.ones(t, t, dtype=torch.bool, device=x.device).triu(1)
        h = self.embed(x) + self.place(torch.arange(t, device=x.device))
        return self.head(self.norm(self.layers(h, mask=future)))


def fit(data, steps=600, context=32, batch=32, lr=3e-3, seed=0):
    torch.manual_seed(seed)
    g = torch.Generator().manual_seed(seed)
    model, warmup = Model(context), 50
    optimizer = torch.optim.AdamW(model.parameters(), lr)
    for step in range(steps):
        share = (step + 1) / warmup if step < warmup else 0.05 + 0.95 * 0.5 * (1 + math.cos(math.pi * step / steps))
        for group in optimizer.param_groups:
            group["lr"] = lr * share
        index = torch.randint(len(data) - context, (batch, 1), generator=g) + torch.arange(context)
        loss = F.cross_entropy(model(data[index]).flatten(0, 1), data[index + 1].flatten())
        optimizer.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
    return model.eval()


@torch.no_grad()
def generate(model, tokens, n, temperature=1.0, generator=None):
    out = list(tokens)
    for _ in range(n):
        scores = model(torch.tensor([out[-model.context:]]))[0, -1]
        if temperature == 0:
            out.append(int(scores.argmax()))
        else:
            out.append(int(torch.multinomial((scores / temperature).softmax(-1), 1, generator=generator)))
    return out


def grammatical(tokens):
    sentences, current = [], None
    for t in tokens:
        if t == START:
            if current is not None:
                sentences.append(current)
            current = []
        elif current is not None:
            current.append(t)
    good = [len(s) >= 3 and s[0] in NAMES and s[-1] == s[0] and s[-2] in VERBS and all(f in FILLERS for f in s[1:-2]) for s in sentences]
    return sum(good) / len(good) if good else 0.0
