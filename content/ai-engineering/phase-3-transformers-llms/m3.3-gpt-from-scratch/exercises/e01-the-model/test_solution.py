import math

import pytest
import torch
import torch.nn.functional as F

from solution import GPT, Config, count


def make(**kw):
    torch.manual_seed(0)
    config = Config(**kw)
    return GPT(config), torch.randint(0, config.vocab, (3, 11)), config


def test_shapes():
    model, x, config = make()
    logits, loss = model(x)
    assert logits.shape == (3, 11, config.vocab) and loss is None
    logits, loss = model(x, x)
    assert logits.shape == (3, 11, config.vocab) and loss.shape == ()


def test_first_loss_is_that_of_guessing():
    model, _, config = make()
    x, y = torch.randint(0, config.vocab, (2, 16, 64))
    assert abs(model(x, y)[1].item() - math.log(config.vocab)) < 0.1


def test_loss_is_the_mean_cross_entropy():
    model, x, _ = make()
    y = x.roll(-1, dims=1)
    logits, loss = model(x, y)
    by_hand = -logits.log_softmax(-1).gather(2, y[..., None]).mean()
    assert torch.allclose(loss, by_hand)


def test_minus_one_is_not_counted():
    model, x, _ = make()
    y = x.clone()
    y[:, 5:] = -1
    logits, loss = model(x, y)
    assert torch.allclose(loss, F.cross_entropy(logits[:, :5].flatten(0, 1), x[:, :5].flatten()))


def test_no_token_sees_the_future():
    model, x, config = make()
    before = model(x)[0]
    for i in range(1, x.shape[1]):
        other = x.clone()
        other[:, i:] = (other[:, i:] + 1) % config.vocab
        after = model(other)[0]
        assert torch.allclose(after[:, :i], before[:, :i], atol=1e-5)
        assert not torch.allclose(after[:, i], before[:, i], atol=1e-5)


def test_order_matters():
    model, x, _ = make()
    other = x.clone()
    other[:, :10] = other[:, :10].flip(1)
    assert not torch.allclose(model(x)[0][:, -1], model(other)[0][:, -1], atol=1e-5)


def test_tied_weights():
    model, *_ = make()
    assert model.head.weight is model.embed.weight


def test_starting_values():
    model, *_ = make(d=96, layers=8, vocab=2000)
    assert abs(model.embed.weight.std().item() - 0.02) < 0.002
    for block in model.blocks:
        assert abs(block.qkv.weight.std().item() - 0.02) < 0.002 and abs(block.gate.weight.std().item() - 0.02) < 0.002
        assert abs(block.attention_out.weight.std().item() - 0.005) < 0.0006 and abs(block.down.weight.std().item() - 0.005) < 0.0006
    assert torch.equal(model.norm.weight, torch.ones(96))


@pytest.mark.parametrize("kw", [{}, dict(vocab=4096, d=192, heads=6, layers=4), dict(d=64, layers=1)])
def test_count(kw):
    model, _, config = make(**kw)
    assert count(config) == sum(p.numel() for p in model.parameters())


def test_too_long():
    model, _, config = make(context=8)
    model(torch.zeros(1, 8, dtype=torch.long))
    with pytest.raises(ValueError):
        model(torch.zeros(1, 9, dtype=torch.long))


def test_every_parameter_learns():
    model, x, _ = make()
    model(x, x.roll(-1, 1))[1].backward()
    assert all(p.grad is not None and p.grad.abs().sum() > 0 for p in model.parameters())
