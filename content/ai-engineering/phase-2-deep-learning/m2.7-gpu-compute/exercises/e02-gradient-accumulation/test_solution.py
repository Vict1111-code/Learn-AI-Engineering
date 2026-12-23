import copy

import pytest
import torch
from solution import accumulated_step, safe_to_accumulate, split_sizes
from torch import nn

torch.set_default_dtype(torch.float64)
X = torch.randn(50, 6, generator=torch.Generator().manual_seed(0))
Y = torch.randint(0, 3, (50,), generator=torch.Generator().manual_seed(1))
CE = nn.CrossEntropyLoss()


def make():
    torch.manual_seed(0)
    return nn.Sequential(nn.Linear(6, 16), nn.LayerNorm(16), nn.Tanh(), nn.Linear(16, 3))


def whole_step(model, optimizer, clip=None, scale=1.0):
    optimizer.zero_grad()
    loss = CE(model(X), Y) * scale
    loss.backward()
    if clip:
        nn.utils.clip_grad_norm_(model.parameters(), clip)
    optimizer.step()
    return loss.item()


def close(a, b):
    return all(torch.allclose(p, q, atol=1e-10) for p, q in zip(a.parameters(), b.parameters()))


def test_split_sizes():
    assert split_sizes(256, 40) == [37] * 4 + [36] * 3
    assert split_sizes(50, 16) == [13, 13, 12, 12]
    assert split_sizes(10, 64) == [10] and split_sizes(8, 4) == [4, 4] and split_sizes(3, 1) == [1, 1, 1]


@pytest.mark.parametrize("limit", [1, 7, 16, 25, 50, 999])
def test_same_as_the_whole_batch(limit):
    a, b = make(), make()
    loss_a = accumulated_step(a, torch.optim.SGD(a.parameters(), 0.5), CE, X, Y, limit)
    loss_b = whole_step(b, torch.optim.SGD(b.parameters(), 0.5))
    assert isinstance(loss_a, float) and loss_a == pytest.approx(loss_b) and close(a, b)


def test_several_steps_with_adam():
    a, b = make(), make()
    oa, ob = torch.optim.AdamW(a.parameters(), 0.01), torch.optim.AdamW(b.parameters(), 0.01)
    for _ in range(5):
        accumulated_step(a, oa, CE, X, Y, 16)
        whole_step(b, ob)
    assert close(a, b)


def test_clipping_comes_at_the_end():
    a, b = make(), make()
    accumulated_step(a, torch.optim.SGD(a.parameters(), 1.0), CE, X, Y, 9, clip=0.05)
    whole_step(b, torch.optim.SGD(b.parameters(), 1.0), clip=0.05)
    assert close(a, b)


def test_never_more_rows_than_allowed():
    seen = []
    m = make()
    m.register_forward_hook(lambda mod, inp, out: seen.append(len(inp[0])))
    accumulated_step(m, torch.optim.SGD(m.parameters(), 0.1), CE, X, Y, 16)
    assert max(seen) <= 16 and sum(seen) == 50


def test_old_gradients_are_removed():
    a, b = make(), make()
    for p in a.parameters():
        p.grad = torch.ones_like(p)
    accumulated_step(a, torch.optim.SGD(a.parameters(), 0.5), CE, X, Y, 16)
    whole_step(b, torch.optim.SGD(b.parameters(), 0.5))
    assert close(a, b)


def test_batch_norm_breaks_the_equality():
    a = nn.Sequential(nn.Linear(6, 8), nn.BatchNorm1d(8), nn.Linear(8, 3))
    b = copy.deepcopy(a)
    accumulated_step(a, torch.optim.SGD(a.parameters(), 0.5), CE, X, Y, 10)
    whole_step(b, torch.optim.SGD(b.parameters(), 0.5))
    assert not close(a, b) and safe_to_accumulate(a) is False


def test_safe_to_accumulate():
    assert safe_to_accumulate(make()) is True
    m = nn.Sequential(nn.Sequential(nn.Conv2d(1, 2, 3), nn.BatchNorm2d(2)))
    assert safe_to_accumulate(m) is False and safe_to_accumulate(m.eval()) is True
