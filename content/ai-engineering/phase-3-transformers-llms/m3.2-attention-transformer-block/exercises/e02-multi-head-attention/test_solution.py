import inspect

import pytest
import torch
from torch import nn

import solution
from solution import MultiHeadAttention, copy_weights, merge_heads, split_heads


def pair(d, heads):
    torch.manual_seed(d + heads)
    theirs = nn.MultiheadAttention(d, heads, bias=False, batch_first=True).double()
    mine = MultiHeadAttention(d, heads).double()
    copy_weights(mine, theirs)
    return mine, theirs


def test_split_heads_keeps_tokens_together():
    x = torch.arange(24).view(1, 4, 6)
    y = split_heads(x, 2)
    assert y.shape == (1, 2, 4, 3)
    assert y[0, 0, 1].tolist() == [6, 7, 8] and y[0, 1, 1].tolist() == [9, 10, 11]


def test_merge_is_the_way_back():
    x = torch.randn(2, 5, 12)
    for heads in (1, 2, 3, 12):
        assert torch.equal(merge_heads(split_heads(x, heads)), x)


@pytest.mark.parametrize("d, heads", [(8, 1), (16, 4), (48, 6)])
def test_same_output_as_pytorch(d, heads):
    mine, theirs = pair(d, heads)
    x = torch.randn(3, 7, d, dtype=torch.double)
    want, weights = theirs(x, x, x, average_attn_weights=False)
    got, w = mine(x, return_weights=True)
    assert torch.allclose(got, want) and torch.allclose(w, weights)


def test_same_output_as_pytorch_with_a_causal_mask():
    mine, theirs = pair(16, 4)
    x = torch.randn(2, 9, 16, dtype=torch.double)
    forbidden = torch.ones(9, 9, dtype=torch.bool).triu(1)
    want, _ = theirs(x, x, x, attn_mask=forbidden)
    assert torch.allclose(mine(x, causal=True), want)


def test_the_past_does_not_know_the_future():
    mine, _ = pair(16, 4)
    x = torch.randn(1, 10, 16, dtype=torch.double)
    y = x.clone()
    y[0, 6:] = torch.randn(4, 16, dtype=torch.double)
    a, b = mine(x, causal=True), mine(y, causal=True)
    assert torch.allclose(a[0, :6], b[0, :6]) and not torch.allclose(a[0, 6:], b[0, 6:])
    assert not torch.allclose(mine(x)[0, :6], mine(y)[0, :6])


def test_weights_add_up_to_one():
    mine, _ = pair(16, 2)
    _, w = mine(torch.randn(2, 5, 16, dtype=torch.double), causal=True, return_weights=True)
    assert w.shape == (2, 2, 5, 5) and torch.allclose(w.sum(-1), torch.ones(2, 2, 5, dtype=torch.double))
    assert (w.triu(1) == 0).all()


def test_parameters_and_gradients():
    mine = MultiHeadAttention(32, 4)
    assert sum(p.numel() for p in mine.parameters()) == 4 * 32 * 32
    mine(torch.randn(2, 6, 32), causal=True).pow(2).mean().backward()
    assert all(p.grad is not None and p.grad.abs().sum() > 0 for p in mine.parameters())


def test_wrong_number_of_heads():
    with pytest.raises(ValueError):
        MultiHeadAttention(10, 3)


def test_written_by_hand():
    source = inspect.getsource(solution.MultiHeadAttention)
    assert "scaled_dot_product_attention" not in source and "MultiheadAttention(" not in source.replace("class MultiHeadAttention(", "")
