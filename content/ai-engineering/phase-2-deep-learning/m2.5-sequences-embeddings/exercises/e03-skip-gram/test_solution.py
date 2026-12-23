import math

import pytest
import torch
from solution import SkipGram, subsample_mask, train_skipgram
from torch import nn


def test_shapes_and_start():
    torch.manual_seed(0)
    m = SkipGram(50, 8)
    assert isinstance(m.centre, nn.Embedding) and m.centre.weight.shape == m.context.weight.shape == (50, 8)
    assert m.centre.weight.abs().max() <= 0.5 / 8 and m.centre.weight.std() > 0.02
    assert not m.context.weight.any()


def test_first_loss_is_k_plus_one_times_log_2():
    m = SkipGram(50, 8)
    loss = m(torch.tensor([1, 2]), torch.tensor([3, 4]), torch.randint(0, 50, (2, 5)))
    assert loss.shape == () and loss.item() == pytest.approx(6 * math.log(2), abs=1e-5)


def test_loss_on_paper():
    m = SkipGram(4, 2)
    with torch.no_grad():
        m.centre.weight.copy_(torch.tensor([[1.0, 0], [0, 2], [0, 0], [0, 0]]))
        m.context.weight.copy_(torch.tensor([[2.0, 0], [0, 1], [-1, 1], [0, 0]]))
    ls = lambda x: -math.log(1 + math.exp(-x))
    row0 = -(ls(2) + ls(0) + ls(1))                    # centre 0 with context 0, negatives 1 and 2
    row1 = -(ls(2) + ls(0) + ls(0))                    # centre 1 with context 1, negatives 0 and 3
    loss = m(torch.tensor([0, 1]), torch.tensor([0, 1]), torch.tensor([[1, 2], [0, 3]]))
    assert loss.item() == pytest.approx((row0 + row1) / 2, abs=1e-5)


def test_only_the_used_rows_get_a_gradient():
    m = SkipGram(10, 4)
    nn.init.normal_(m.context.weight)
    m(torch.tensor([1]), torch.tensor([2]), torch.tensor([[3, 4]])).backward()
    assert torch.where(m.centre.weight.grad.abs().sum(1) > 0)[0].tolist() == [1]
    assert torch.where(m.context.weight.grad.abs().sum(1) > 0)[0].tolist() == [2, 3, 4]


def test_subsampling():
    counts = torch.tensor([90_000, 9_990, 10])
    ids = torch.cat([torch.full((20_000,), i) for i in range(3)])
    keep = subsample_mask(ids, counts, 1e-3, torch.Generator().manual_seed(0))
    share = keep.view(3, -1).float().mean(dim=1).tolist()
    assert keep.dtype == torch.bool
    assert share == pytest.approx([math.sqrt(1e-3 / 0.9), math.sqrt(1e-3 / 0.0999), 1.0], abs=0.01)


def make_pairs():
    """Words 0-9 appear with each other, and so do 10-19."""
    g = torch.Generator().manual_seed(0)
    c = torch.randint(0, 20, (20_000,), generator=g)
    return torch.stack([c, c // 10 * 10 + torch.randint(0, 10, (20_000,), generator=g)], dim=1)


def test_it_finds_the_two_groups():
    pairs = make_pairs()
    E = train_skipgram(pairs, torch.bincount(pairs[:, 0]), dim=8, steps=300)
    assert E.shape == (20, 8) and not E.requires_grad
    assert torch.allclose(E.norm(dim=1), torch.ones(20), atol=1e-5)
    S = E @ E.T
    same = (torch.arange(20)[:, None] // 10) == (torch.arange(20)[None] // 10)
    same.fill_diagonal_(False)
    other = (torch.arange(20)[:, None] // 10) != (torch.arange(20)[None] // 10)
    assert S[same].mean() > S[other].mean() + 0.5


def test_training_is_repeatable():
    pairs = make_pairs()
    counts = torch.bincount(pairs[:, 0])
    a, b = (train_skipgram(pairs, counts, 4, 20, seed=3) for _ in range(2))
    assert torch.equal(a, b)
