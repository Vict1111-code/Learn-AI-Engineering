import math

import pytest
import torch
from solution import can_memorize, first_bad_layer, first_loss, mixes_rows, silent_parameters
from torch import nn

X = torch.randn(16, 6, generator=torch.Generator().manual_seed(0))
Y = torch.arange(16) % 4


def make(*middle):
    torch.manual_seed(0)
    return nn.Sequential(nn.Linear(6, 32), *middle, nn.ReLU(), nn.Linear(32, 4))


class NoGradients(nn.Module):
    """The softest of all bugs: a detach in the middle of the model."""

    def __init__(self):
        super().__init__()
        self.first, self.unused, self.last = nn.Linear(6, 8), nn.Linear(3, 3), nn.Linear(8, 4)

    def forward(self, x):
        return self.last(torch.relu(self.first(x)).detach())


def clean(model):
    return all(p.grad is None for p in model.parameters())


def test_first_loss():
    m = make()
    nn.init.zeros_(m[-1].weight)
    nn.init.zeros_(m[-1].bias)
    loss, expected = first_loss(m, X, Y, 4)
    assert loss == pytest.approx(math.log(4), abs=1e-5) and expected == pytest.approx(math.log(4))
    with torch.no_grad():
        m[-1].weight.normal_(0, 50)
    assert first_loss(m, X, Y, 4)[0] > 10 and clean(m)


def test_a_healthy_model_can_memorize():
    assert can_memorize(make, X, Y) is True


def test_a_broken_model_cannot():
    assert can_memorize(lambda: nn.Sequential(nn.Linear(6, 4), nn.Softmax(dim=1)), X, Y) is False      # double softmax
    assert can_memorize(make, X, Y, steps=1) is False


def test_silent_parameters():
    m = NoGradients()
    assert silent_parameters(m, X, Y) == ["first.weight", "first.bias", "unused.weight", "unused.bias"]
    assert clean(m) and silent_parameters(make(), X, Y) == []


def test_frozen_parameters_are_not_reported():
    m = make()
    m[0].requires_grad_(False)
    assert silent_parameters(m, X, Y) == []


def test_old_gradients_do_not_hide_a_problem():
    m = NoGradients()
    m.unused.weight.grad = torch.ones(3, 3)
    assert "unused.weight" in silent_parameters(m, X, Y)


def test_mixes_rows():
    m = make(nn.BatchNorm1d(32))
    assert mixes_rows(m, X) is True
    assert mixes_rows(m.eval(), X) is False
    assert mixes_rows(nn.Sequential(nn.Linear(6, 4), nn.Softmax(dim=0)), X) is True
    assert clean(m) and not X.requires_grad


class Log(nn.Module):
    def forward(self, x):
        return x.log()


class Backwards(nn.Module):
    """The layers are defined in one order and run in another."""

    def __init__(self):
        super().__init__()
        self.second, self.first = nn.Linear(6, 6), Log()

    def forward(self, x):
        return self.second(self.first(x))


def test_first_bad_layer():
    m = nn.Sequential(nn.Linear(6, 6), nn.Sequential(nn.ReLU(), Log()), nn.Linear(6, 4))
    assert first_bad_layer(m, X) == "1.1"
    assert first_bad_layer(make(), X) is None
    assert first_bad_layer(Backwards(), -X.abs()) == "first"


def test_hooks_are_removed_also_after_an_error():
    m = make()
    first_bad_layer(m, X)
    with pytest.raises(RuntimeError):
        first_bad_layer(m, torch.randn(2, 5))
    assert all(len(layer._forward_hooks) == 0 for layer in m.modules())


def test_weights_are_not_changed():
    m = make()
    before = {k: v.clone() for k, v in m.state_dict().items()}
    first_loss(m, X, Y, 4), silent_parameters(m, X, Y), mixes_rows(m, X), first_bad_layer(m, X)
    assert all(torch.equal(v, before[k]) for k, v in m.state_dict().items())
