import pytest
import torch
from solution import ResidualBlock, SmallResNet, count_parameters
from torch import nn


@pytest.fixture(autouse=True)
def seed():
    torch.manual_seed(0)


def test_block_shapes():
    x = torch.randn(2, 8, 11, 14)
    assert ResidualBlock(8, 8)(x).shape == (2, 8, 11, 14)
    assert ResidualBlock(8, 12)(x).shape == (2, 12, 11, 14)
    assert ResidualBlock(8, 8, stride=2)(x).shape == (2, 8, 6, 7)


def test_a_new_block_does_nothing():
    x = torch.randn(4, 8, 6, 6).abs()              # relu leaves positive numbers alone
    assert torch.allclose(ResidualBlock(8, 8)(x), x)


def test_the_block_can_still_learn():
    x, block = torch.randn(4, 8, 6, 6), ResidualBlock(8, 8)
    opt = torch.optim.SGD(block.parameters(), 0.1)
    for _ in range(3):
        opt.zero_grad()
        ((block(x) - 1) ** 2).mean().backward()
        opt.step()
    convs = [m for m in block.modules() if isinstance(m, nn.Conv2d)]
    assert len(convs) == 2 and all(c.weight.grad.abs().sum() > 0 for c in convs)


def test_block_parameters_on_paper():
    assert count_parameters(ResidualBlock(8, 8)) == 2 * (8 * 8 * 9) + 2 * 16
    assert count_parameters(ResidualBlock(8, 16, 2)) == 8 * 16 * 9 + 16 * 16 * 9 + 2 * 32 + 8 * 16 + 32


def test_network_output_for_several_image_sizes():
    net = SmallResNet(3, 7)
    for h, w in ((28, 28), (32, 48), (9, 9)):
        assert net(torch.randn(2, 3, h, w)).shape == (2, 7)


def test_network_parameters_on_paper():
    net = SmallResNet(1, 10)
    assert isinstance(net.head, nn.Linear) and count_parameters(net) == 77754


def test_frozen_parameters_are_not_counted():
    net = SmallResNet(1, 10)
    net.head.requires_grad_(False)
    assert count_parameters(net) == 77754 - 650


def test_it_returns_logits():
    out = SmallResNet(1, 3)(torch.randn(8, 1, 16, 16))
    assert not torch.allclose(out.sum(dim=1), torch.ones(8))


def test_it_learns_bars():
    g = torch.Generator().manual_seed(1)
    x, y = 0.3 * torch.randn(64, 1, 12, 12, generator=g), torch.arange(64) % 2
    for i in range(64):                            # a horizontal or a vertical bar at a random place
        p = int(torch.randint(1, 11, (1,), generator=g))
        if y[i]:
            x[i, 0, p] += 2
        else:
            x[i, 0, :, p] += 2
    net = SmallResNet(1, 2, widths=(8, 16))
    opt = torch.optim.AdamW(net.parameters(), 0.01)
    for _ in range(40):
        opt.zero_grad()
        nn.functional.cross_entropy(net(x), y).backward()
        opt.step()
    net.eval()
    assert (net(x).argmax(1) == y).float().mean() > 0.95
