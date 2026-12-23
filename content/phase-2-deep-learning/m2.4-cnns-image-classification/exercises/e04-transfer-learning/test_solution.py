import pytest
import torch
from solution import extract_features, freeze_backbone, parameter_groups, replace_head, training_mode
from torch import nn


class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv, self.norm, self.drop = nn.Conv2d(1, 6, 3), nn.BatchNorm2d(6), nn.Dropout(0.5)
        self.head_norm = nn.BatchNorm2d(6)                 # part of the backbone, whatever its name says
        self.head = nn.Linear(6, 10)

    def forward(self, x):
        return self.head(self.drop(self.head_norm(torch.relu(self.norm(self.conv(x)))).mean(dim=(2, 3))))


@pytest.fixture
def net():
    torch.manual_seed(0)
    return Net()


X = torch.randn(20, 1, 8, 8, generator=torch.Generator().manual_seed(1))


def state(model):
    return {k: v.clone() for k, v in model.state_dict().items()}


def test_replace_head(net):
    conv = net.conv.weight.clone()
    assert replace_head(net, 5) is net
    assert net(X).shape == (20, 5) and torch.equal(net.conv.weight, conv)


def test_freeze(net):
    freeze_backbone(net)
    assert [n for n, p in net.named_parameters() if p.requires_grad] == ["head.weight", "head.bias"]


def test_frozen_batch_norm_does_not_drift(net):
    freeze_backbone(net)
    training_mode(net)
    before = state(net)
    net(X * 5 + 3)
    assert net.training and net.drop.training and not net.norm.training
    assert all(torch.equal(v, before[k]) for k, v in net.state_dict().items())


def test_batch_norm_that_learns_stays_in_training_mode(net):
    net.eval()
    training_mode(net)
    assert net.norm.training and net.drop.training


def test_parameter_groups(net):
    backbone, head = parameter_groups(net, 1e-4, 1e-2)
    assert (backbone["lr"], head["lr"]) == (1e-4, 1e-2)
    assert len(backbone["params"]) == 6 and len(head["params"]) == 2
    torch.optim.AdamW([backbone, head])


def test_groups_leave_out_what_is_frozen(net):
    freeze_backbone(net)
    only, = parameter_groups(net, 1e-4, 1e-2)
    assert only["lr"] == 1e-2 and len(only["params"]) == 2


def test_features_are_what_the_head_receives(net):
    head = net.head
    f = extract_features(net, X, batch_size=7)
    assert f.shape == (20, 6) and not f.requires_grad
    assert net.head is head and net.training
    net.eval()
    assert torch.allclose(net.head(f), net(X), atol=1e-6)
    extract_features(net, X)
    assert not net.training


def test_every_layer_gets_its_own_mode_back(net):
    freeze_backbone(net)
    training_mode(net)
    extract_features(net, X)
    assert net.drop.training and not net.norm.training


def test_the_head_comes_back_after_an_error(net):
    head = net.head
    with pytest.raises(RuntimeError):
        extract_features(net, torch.randn(2, 3, 8, 8))
    assert net.head is head and net.training


def test_training_the_head_leaves_the_backbone_alone(net):
    replace_head(net, 3)
    freeze_backbone(net)
    before = state(net)
    opt = torch.optim.SGD(parameter_groups(net, 1.0, 0.5))
    for _ in range(3):
        training_mode(net)
        opt.zero_grad()
        nn.functional.cross_entropy(net(X), torch.arange(20) % 3).backward()
        opt.step()
    changed = [k for k, v in net.state_dict().items() if not torch.equal(v, before[k])]
    assert changed == ["head.weight", "head.bias"]
