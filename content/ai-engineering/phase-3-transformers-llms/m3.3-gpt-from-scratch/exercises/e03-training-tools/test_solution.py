import copy

import pytest
import torch
import torch.nn.functional as F
from torch import nn

from solution import accumulated_step, evaluate, learning_rate, memorize, parameter_groups


class Tiny(nn.Module):
    """Predicts the next token from this one. Enough to test the tools."""

    def __init__(self, vocab=12, d=16, drop=0.0):
        super().__init__()
        self.embed, self.norm, self.middle, self.drop = nn.Embedding(vocab, d), nn.LayerNorm(d), nn.Linear(d, d), nn.Dropout(drop)
        self.head = nn.Linear(d, vocab, bias=False)
        self.head.weight = self.embed.weight

    def forward(self, x, y):
        h = self.embed(x)
        logits = self.head(self.drop(self.norm(h + torch.tanh(self.middle(h)))))
        return logits, F.cross_entropy(logits.flatten(0, 1), y.flatten())


@pytest.fixture
def setup():
    torch.manual_seed(0)
    x = torch.randint(0, 12, (8, 10))
    return Tiny(), x, (x * 5 + 1) % 12


def test_learning_rate():
    f = lambda s: learning_rate(s, 1000, 0.01, 100)
    assert f(0) == pytest.approx(0.0001) and f(49) == pytest.approx(0.005) and f(99) == pytest.approx(0.01)
    assert f(100) == pytest.approx(0.01) and f(550) == pytest.approx(0.0055) and f(1000) == f(5000) == pytest.approx(0.001)
    values = [f(s) for s in range(100, 1001)]
    assert values == sorted(values, reverse=True)
    assert learning_rate(500, 500, 1.0, 10, low=0) == 0


def test_parameter_groups(setup):
    model = setup[0]
    a, b = parameter_groups(model, 0.1)
    assert a["weight_decay"] == 0.1 and b["weight_decay"] == 0
    assert {p.dim() for p in a["params"]} == {2} and {p.dim() for p in b["params"]} == {1}
    assert len(a["params"]) == 2 and len(b["params"]) == 3
    torch.optim.AdamW([a, b], 1e-3)


def step(model, batches, **kw):
    out = accumulated_step(model, torch.optim.SGD(model.parameters(), 0.1), batches, **kw)
    return out, torch.cat([p.detach().flatten() for p in model.parameters()])


def test_many_small_batches_are_one_large_one(setup):
    model, x, y = setup
    other = copy.deepcopy(model)
    (loss, length), a = step(model, [(x, y)], clip=1e9)
    (loss4, length4), b = step(other, list(zip(x.split(2), y.split(2))), clip=1e9)
    assert torch.allclose(a, b, atol=1e-6) and loss4 == pytest.approx(loss, abs=1e-5) and length4 == pytest.approx(length, rel=1e-4)


def test_clipping(setup):
    model, x, y = setup
    before = torch.cat([p.detach().flatten().clone() for p in model.parameters()])
    (_, length), after = step(model, [(x, y)], clip=0.01)
    assert length > 0.01 and (after - before).norm().item() == pytest.approx(0.1 * 0.01, rel=1e-2)


def test_old_gradients_are_forgotten(setup):
    model, x, y = setup
    other = copy.deepcopy(model)
    for p in model.parameters():
        p.grad = torch.ones_like(p) * 100
    assert torch.allclose(step(model, [(x, y)])[1], step(other, [(x, y)])[1])


def test_evaluate(setup):
    model, x, y = setup
    want = model(x, y)[1].item()
    for batch in (3, 8, 100):
        assert evaluate(model, x, y, batch) == pytest.approx(want, abs=1e-5)
    assert all(p.grad is None for p in model.parameters())


def test_evaluate_keeps_the_mode():
    torch.manual_seed(0)
    model, x = Tiny(drop=0.5), torch.randint(0, 12, (6, 10))
    assert evaluate(model, x, x) == evaluate(model, x, x) and model.training
    model.eval()
    evaluate(model, x, x)
    assert not model.training


def test_memorize(setup):
    assert memorize(*setup) < 0.05
