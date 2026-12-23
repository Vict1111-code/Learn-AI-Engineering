import pytest
import torch
from solution import CharRNN, generate, get_batch, rnn_step
from torch import nn


def gen(seed=0):
    return torch.Generator().manual_seed(seed)


def test_one_step_equals_pytorch():
    torch.manual_seed(0)
    rnn = nn.RNN(3, 5, batch_first=True)
    x, h = torch.randn(2, 4, 3), torch.zeros(2, 5)
    expected, _ = rnn(x)
    for t in range(4):
        h = rnn_step(x[:, t], h, rnn.weight_ih_l0.T, rnn.weight_hh_l0.T, rnn.bias_ih_l0 + rnn.bias_hh_l0)
        assert torch.allclose(h, expected[:, t], atol=1e-6)


def test_batch_targets_are_one_step_ahead():
    x, y = get_batch(torch.arange(100), 8, 16, gen())
    assert x.shape == y.shape == (16, 8)
    assert torch.equal(y, x + 1) and torch.equal(x[:, 1:], y[:, :-1])


def test_every_start_can_occur():
    x, y = get_batch(torch.arange(10), 7, 500, gen())
    assert sorted(set(x[:, 0].tolist())) == [0, 1, 2] and y.max() == 9


def test_model_shapes_and_memory():
    m = CharRNN(11, 4, 6)
    x = torch.randint(0, 11, (2, 9))
    logits, h = m(x)
    assert logits.shape == (2, 9, 11)
    first, h1 = m(x[:, :5])
    second, h2 = m(x[:, 5:], h1)
    assert torch.allclose(torch.cat([first, second], dim=1), logits, atol=1e-5)
    assert torch.allclose(h2, h, atol=1e-5)


class Counter(nn.Module):
    """Always wants the next number, modulo 10. Its memory is the number of tokens it has read."""

    def __init__(self, strength=5.0):
        super().__init__()
        self.calls, self.strength = [], strength

    def forward(self, x, h=None):
        self.calls.append((x.shape, h))
        logits = self.strength * nn.functional.one_hot((x + 1) % 10, 10).float()
        return logits, (h or 0) + x.shape[1]


def test_generate_feeds_only_the_newest():
    m = Counter()
    assert generate(m, [3, 4], 4, 0, gen()) == [5, 6, 7, 8]
    shapes, memory = [s for s, _ in m.calls], [h for _, h in m.calls]
    assert shapes[0] == (1, 2) and set(shapes[1:]) == {(1, 1)}
    assert memory[:4] == [None, 2, 3, 4]


def test_temperature():
    def rule_followed(temperature):
        out = [0] + generate(Counter(), [0], 400, temperature, gen(1))
        return sum(b == (a + 1) % 10 for a, b in zip(out, out[1:])) / 400
    cold, normal, hot = rule_followed(0.5), rule_followed(1.0), rule_followed(10.0)
    assert cold > 0.99 and normal == pytest.approx(0.943, abs=0.04) and hot < 0.3


def test_generate_is_repeatable_and_records_no_graph():
    torch.manual_seed(0)
    m = CharRNN(10, 4, 8)
    assert generate(m, [1], 30, 1.0, gen(5)) == generate(m, [1], 30, 1.0, gen(5))
    assert generate(m, [1], 30, 1.0, gen(5)) != generate(m, [1], 30, 1.0, gen(6))
    assert all(p.grad is None for p in m.parameters())


def test_it_learns_to_count():
    data = torch.arange(600) % 7
    torch.manual_seed(0)
    m, g = CharRNN(7, 8, 16), gen()
    opt = torch.optim.Adam(m.parameters(), 0.02)
    for _ in range(80):
        x, y = get_batch(data, 10, 16, g)
        opt.zero_grad()
        nn.functional.cross_entropy(m(x)[0].flatten(0, 1), y.flatten()).backward()
        opt.step()
    assert generate(m, [2, 3], 9, 0, g) == [4, 5, 6, 0, 1, 2, 3, 4, 5]
