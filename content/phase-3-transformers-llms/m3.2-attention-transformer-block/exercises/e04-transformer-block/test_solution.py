import pytest
import torch
import torch.nn.functional as F
from torch import nn

from solution import Block, FeedForward, RMSNorm, hidden_size, parameters_of_block, trace


def test_rmsnorm_like_pytorch():
    torch.manual_seed(0)
    x = torch.randn(2, 5, 16) * 7 + 3
    mine, theirs = RMSNorm(16), nn.RMSNorm(16, eps=1e-6)
    assert [n for n, _ in mine.named_parameters()] == ["weight"]
    with torch.no_grad():
        theirs.weight.copy_(torch.randn(16))
        mine.weight.copy_(theirs.weight)
    assert torch.allclose(mine(x), theirs(x), atol=1e-6)


def test_rmsnorm_of_zeros_is_finite():
    assert (RMSNorm(4)(torch.zeros(1, 4)) == 0).all()


def test_hidden_size():
    assert [hidden_size(d) for d in (64, 48, 384, 512)] == [176, 128, 1024, 1368]
    assert hidden_size(512, multiple=256) == 1536 and isinstance(hidden_size(64), int)


def test_feed_forward():
    torch.manual_seed(0)
    f, x = FeedForward(8, 24), torch.randn(3, 8)
    assert torch.allclose(f(x), f.down(F.silu(f.gate(x)) * f.up(x)))
    assert sum(p.numel() for p in f.parameters()) == 3 * 8 * 24


@pytest.mark.parametrize("d, heads", [(16, 2), (64, 4), (96, 8)])
def test_number_of_parameters(d, heads):
    assert parameters_of_block(d) == sum(p.numel() for p in Block(d, heads).parameters())


def test_a_silent_block_lets_everything_through():
    block, x = Block(16, 2), torch.randn(2, 5, 16)
    with torch.no_grad():
        block.attention.out.weight.zero_()
        block.feed_forward.down.weight.zero_()
    assert torch.equal(block(x), x)


def test_normalization_comes_first():
    torch.manual_seed(1)
    block, x = Block(16, 2), torch.randn(2, 5, 16)
    middle = x + block.attention(block.norm1(x))
    assert torch.allclose(block(x), middle + block.feed_forward(block.norm2(middle)))


def test_the_past_does_not_know_the_future():
    torch.manual_seed(2)
    block, x = Block(16, 2), torch.randn(1, 8, 16)
    y = x.clone()
    y[0, 5:] += 1
    a, b = block(x), block(y)
    assert torch.allclose(a[0, :5], b[0, :5], atol=1e-6) and not torch.allclose(a[0, 5:], b[0, 5:])


def test_trace():
    got = trace(Block(16, 2), torch.randn(3, 7, 16))
    small, wide = (3, 7, 16), (3, 7, hidden_size(16))
    assert got == [("input", small), ("norm1", small), ("attention", small), ("after attention", small), ("norm2", small),
                   ("gate", wide), ("up", wide), ("down", small), ("output", small)]
