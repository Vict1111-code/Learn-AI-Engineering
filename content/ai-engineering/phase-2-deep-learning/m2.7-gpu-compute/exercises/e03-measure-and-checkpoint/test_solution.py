import pytest
import torch
from solution import CheckpointedStack, best_segment, saved_bytes
from torch import nn


def blocks(n=8, d=64, dropout=0.0):
    torch.manual_seed(0)
    return [nn.Sequential(nn.Linear(d, d), nn.Tanh(), nn.Linear(d, d), nn.Dropout(dropout), nn.Tanh()) for _ in range(n)]


def test_one_product():
    a, b = torch.randn(10, 5, requires_grad=True), torch.randn(10, 5, requires_grad=True)
    assert saved_bytes(lambda: (a * b).sum()) == 2 * 10 * 5 * 4
    assert saved_bytes(lambda: (a * b).sum(), exclude=[a]) == 10 * 5 * 4


def test_the_same_memory_counts_once():
    a = torch.randn(100, requires_grad=True)
    assert saved_bytes(lambda: (a * a).sum()) == 400


def test_a_sum_keeps_nothing():
    a = torch.randn(100, requires_grad=True)
    assert saved_bytes(lambda: (a + a).sum()) == 0


def test_addresses_that_are_used_again():
    def fn():
        x, total = torch.randn(1000, requires_grad=True), 0
        for _ in range(20):
            total = total + (x * 2).tanh().sum()          # 20 separate results of 4,000 bytes
        return total
    assert saved_bytes(fn) == 20 * 4000


def test_an_mlp_matches_the_estimate_on_paper():
    model = nn.Sequential(nn.Linear(20, 100), nn.ReLU(), nn.Linear(100, 100), nn.ReLU(), nn.Linear(100, 1))
    x = torch.randn(32, 20)
    # the input and both relu results; the relu result is also the input of the next layer
    assert saved_bytes(lambda: model(x).sum(), exclude=model.parameters()) == 32 * (20 + 100 + 100) * 4


def test_stack_is_registered_and_correct():
    x = torch.randn(4, 64)
    plain = nn.Sequential(*blocks())
    for every in (0, 1, 3, 8, 99):
        stack = CheckpointedStack(blocks(), every)
        assert len(list(stack.parameters())) == 32
        assert torch.allclose(stack(x), plain(x))


def test_gradients_are_the_same_also_with_dropout():
    x, grads = torch.randn(4, 64), []
    for every in (0, 3):
        stack = CheckpointedStack(blocks(dropout=0.5), every)
        torch.manual_seed(7)
        stack(x).square().sum().backward()
        grads.append([p.grad for p in stack.parameters()])
    assert all(torch.allclose(a, b) for a, b in zip(*grads))


def test_checkpointing_keeps_less():
    x = torch.randn(256, 64)
    kept = {}
    for every in (0, 1, 4):
        stack = CheckpointedStack(blocks(), every)
        kept[every] = saved_bytes(lambda: stack(x).sum(), exclude=stack.parameters())
    assert kept[1] < 0.7 * kept[0] and kept[4] < 0.4 * kept[1]


def test_no_checkpointing_in_evaluation_mode():
    calls = []
    b = blocks(4)
    b[0].register_forward_hook(lambda *a: calls.append(1))
    stack = CheckpointedStack(b, 2)
    stack(torch.randn(2, 64)).sum().backward()
    assert len(calls) == 2                                # computed again in the backward pass
    calls.clear()
    stack.eval()(torch.randn(2, 64)).sum().backward()
    assert len(calls) == 1


def test_best_segment():
    assert [best_segment(n) for n in (1, 4, 16, 100)] == [1, 2, 4, 10]
    assert best_segment(24) == min(range(1, 25), key=lambda k: (-(-24 // k) + k, k))
