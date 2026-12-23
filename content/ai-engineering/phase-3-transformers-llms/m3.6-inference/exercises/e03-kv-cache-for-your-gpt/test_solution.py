import pytest
import torch

from solution import GPT, Config, generate


@pytest.fixture(scope="module")
def model():
    torch.manual_seed(0)
    m = GPT(Config()).eval()
    with torch.no_grad():                       # larger weights than at the start, so that mistakes show
        for p in m.parameters():
            if p.dim() == 2:
                p.mul_(8)
    return m


tokens = torch.randint(0, 512, (2, 20), generator=torch.Generator().manual_seed(1))


@torch.no_grad()
def test_prefill_gives_the_same_logits(model):
    logits, caches = model.forward_cached(tokens)
    assert torch.allclose(logits, model(tokens), atol=1e-5)
    assert len(caches) == 3 and all(k.shape == v.shape == (2, 4, 20, 12) for k, v in caches)


@torch.no_grad()
def test_one_token_at_a_time(model):
    full, caches, steps = model(tokens), None, []
    for t in range(20):
        logits, caches = model.forward_cached(tokens[:, t:t + 1], caches)
        steps.append(logits)
    assert torch.allclose(torch.cat(steps, 1), full, atol=1e-5)


@torch.no_grad()
def test_steps_of_different_sizes(model):
    full, caches, parts = model(tokens), None, []
    for a, b in ((0, 7), (7, 8), (8, 12), (12, 20)):
        logits, caches = model.forward_cached(tokens[:, a:b], caches)
        parts.append(logits)
    assert torch.allclose(torch.cat(parts, 1), full, atol=1e-5)


@torch.no_grad()
def test_the_cache_is_not_changed_in_place(model):
    _, caches = model.forward_cached(tokens[:, :5])
    kept = [(k.clone(), v.clone()) for k, v in caches]
    model.forward_cached(tokens[:, 5:6], caches)
    assert all(torch.equal(k, k2) and torch.equal(v, v2) for (k, v), (k2, v2) in zip(caches, kept))


@torch.no_grad()
def test_the_context_limit(model):
    _, caches = model.forward_cached(torch.zeros(1, 60, dtype=torch.long))
    model.forward_cached(torch.zeros(1, 4, dtype=torch.long), caches)
    with pytest.raises(ValueError):
        model.forward_cached(torch.zeros(1, 5, dtype=torch.long), caches)


def test_greedy_generation_is_the_same(model):
    prompt = tokens[0, :10].tolist()
    a, b = generate(model, prompt, 30), generate(model, prompt, 30, use_cache=False)
    assert a == b and len(a) == 40 and a[:10] == prompt


def test_sampling_is_the_same_with_the_same_seed(model):
    prompt = tokens[1, :5].tolist()
    a = generate(model, prompt, 25, temperature=1.0, generator=torch.Generator().manual_seed(4))
    b = generate(model, prompt, 25, use_cache=False, temperature=1.0, generator=torch.Generator().manual_seed(4))
    assert a == b


def test_no_gradients_are_kept(model):
    out = generate(model, [1, 2, 3], 3)
    assert all(isinstance(t, int) for t in out) and all(p.grad is None for p in model.parameters())
