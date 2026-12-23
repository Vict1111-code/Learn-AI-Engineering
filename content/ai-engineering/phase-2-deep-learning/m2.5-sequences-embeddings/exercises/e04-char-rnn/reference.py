import torch
from torch import nn


def rnn_step(x, h, Wx, Wh, b):
    return torch.tanh(x @ Wx + h @ Wh + b)


def get_batch(data, T, B, generator):
    starts = torch.randint(0, len(data) - T, (B,), generator=generator)
    rows = starts[:, None] + torch.arange(T + 1)
    chunk = data[rows]
    return chunk[:, :-1], chunk[:, 1:]


class CharRNN(nn.Module):
    def __init__(self, vocab, dim, hidden):
        super().__init__()
        self.embed = nn.Embedding(vocab, dim)
        self.rnn = nn.RNN(dim, hidden, batch_first=True)
        self.out = nn.Linear(hidden, vocab)

    def forward(self, x, h=None):
        y, h = self.rnn(self.embed(x), h)
        return self.out(y), h


@torch.no_grad()
def generate(model, start, n, temperature, generator):
    logits, h = model(torch.tensor([start]))
    new = []
    for _ in range(n):
        last = logits[0, -1]
        if temperature == 0:
            token = last.argmax()
        else:
            token = torch.multinomial((last / temperature).softmax(dim=0), 1, generator=generator)[0]
        new.append(int(token))
        logits, h = model(token.view(1, 1), h)
    return new
