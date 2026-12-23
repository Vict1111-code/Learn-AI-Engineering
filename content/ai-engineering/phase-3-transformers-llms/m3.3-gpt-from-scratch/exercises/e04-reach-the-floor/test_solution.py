import pytest
import torch
import torch.nn.functional as F
from torch import nn

from solution import FLOOR, START, VOCAB, fit, generate, grammatical, make_text


@pytest.fixture(scope="module")
def trained():
    return fit(make_text(6000, seed=1))


def loss_on_new_text(model):
    data, t = make_text(2000, seed=2), model.context
    n = (len(data) - 1) // t
    with torch.no_grad():
        logits = model(data[:n * t].view(n, t))
    # The first places of a window may begin in the middle of a sentence, so only the second half is measured.
    return F.cross_entropy(logits[:, t // 2:].flatten(0, 1), data[1:n * t + 1].view(n, t)[:, t // 2:].flatten()).item()


def test_the_floor_is_reached(trained):
    assert not trained.training
    loss = loss_on_new_text(trained)
    assert loss < FLOOR * 1.04, f"loss {loss:.3f}, floor {FLOOR:.3f}"
    assert loss > FLOOR * 0.95, "better than possible: look for a leak from the future"


def test_the_same_seed_gives_the_same_model():
    data = make_text(300, seed=3)
    a, b, c = (fit(data, steps=5, seed=s) for s in (0, 0, 1))
    assert torch.equal(a.head.weight, b.head.weight) and not torch.equal(a.head.weight, c.head.weight)


def test_the_model_writes_correct_sentences(trained):
    text = generate(trained, [START], 600, generator=torch.Generator().manual_seed(0))
    assert len(text) == 601 and all(isinstance(t, int) for t in text)
    assert grammatical(text) >= 0.95


class Counter(nn.Module):
    """Always wants the next number after the last one, a little."""

    context = 4

    def forward(self, x):
        assert x.shape[1] <= self.context, "the model was shown more than its context"
        return 2.0 * F.one_hot((x + 1) % VOCAB, VOCAB).float()


def test_generate():
    assert generate(Counter(), [3], 6, temperature=0) == [3, 4, 5, 6, 7, 8, 9]
    prompt = [1, 2]
    a, b = (generate(Counter(), prompt, 50, generator=torch.Generator().manual_seed(5)) for _ in range(2))
    assert a == b and prompt == [1, 2] and a[:2] == [1, 2]


def test_temperature():
    def share(temperature):
        text = generate(Counter(), [0], 400, temperature, torch.Generator().manual_seed(0))
        return sum((b - a) % VOCAB == 1 for a, b in zip(text, text[1:])) / 400
    assert share(0.3) > 0.9 and 0.13 < share(1.0) < 0.38 and share(10) < 0.12


def test_grammatical():
    good, short = [START, 3, 9, 12, 20, 3], [START, 5, 19, 5]
    assert grammatical(good + short + [START]) == 1.0
    assert grammatical([7, 7] + good + [START, 3, 9, 20, 4] + [START]) == 0.5
    for bad in ([START, 3, 3], [START, 3, 9, 3], [START, 9, 20, 9], [START, 3, 20, 9, 3], [START, 3, 20, 21, 3], [START, 3, 20, 3, 3], [START]):
        assert grammatical(bad + [START]) == 0.0
    assert grammatical([]) == 0.0 and grammatical(good) == 0.0
    assert grammatical(make_text(200, 4).tolist()) == 1.0
