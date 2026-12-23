import pytest
import torch
import torch.nn.functional as F
from solution import (
    bug01_linear, bug02_mse, bug03_flatten, bug04_channels_first, bug05_unit_rows,
    bug06_normalize_channels, bug07_sequence_loss, bug08_probabilities, bug09_mean_without_padding, bug10_pair_scores,
)


@pytest.fixture(autouse=True)
def seed():
    torch.manual_seed(0)


def close(a, b):
    assert a.shape == b.shape, f"shape {tuple(a.shape)}, expected {tuple(b.shape)}"
    assert torch.allclose(a, b, atol=1e-6)


def test_bug01():
    x, layer = torch.randn(4, 3), torch.nn.Linear(3, 5)
    close(bug01_linear(x, layer.weight.T, layer.bias), layer(x))


def test_bug01_square_weights():
    W = torch.tensor([[1.0, 2.0], [3.0, 4.0]])
    close(bug01_linear(torch.tensor([[1.0, 0.0]]), W, torch.zeros(2)), torch.tensor([[1.0, 2.0]]))


def test_bug02():
    y = torch.tensor([1.0, 2.0, 3.0])
    close(bug02_mse(y[:, None], y), torch.tensor(0.0))
    close(bug02_mse(y[:, None] + 2, y), torch.tensor(4.0))
    close(bug02_mse(torch.tensor([[3.0]]), torch.tensor([1.0])), torch.tensor(4.0))


def test_bug03():
    x = torch.arange(2 * 3 * 4 * 5).view(2, 3, 4, 5)
    close(bug03_flatten(x), torch.stack([x[0].reshape(-1), x[1].reshape(-1)]))


def test_bug04():
    x = torch.randn(2, 4, 5, 3)
    out = bug04_channels_first(x)
    assert out.shape == (2, 3, 4, 5)
    assert out[1, 2, 3, 4] == x[1, 3, 4, 2] and out[0, 1, 0, 3] == x[0, 0, 3, 1]


def test_bug05():
    for x in (torch.randn(4, 6), torch.randn(5, 5)):
        close(bug05_unit_rows(x).norm(dim=1), torch.ones(len(x)))


def test_bug06():
    mean, std = torch.tensor([1.0, 2.0, 3.0]), torch.tensor([1.0, 2.0, 4.0])
    for width in (5, 3):                           # width 3 equals the number of channels
        z = torch.randn(2, 3, 4, width)
        images = torch.stack([z[:, c] * std[c] + mean[c] for c in range(3)], dim=1)
        close(bug06_normalize_channels(images, mean, std), z)


def test_bug07():
    for B, T, V in ((2, 5, 7), (2, 7, 7)):         # T equal to V hides the bug
        logits, targets = torch.randn(B, T, V), torch.randint(0, V, (B, T))
        one_by_one = torch.stack([F.cross_entropy(logits[b, t][None], targets[b, t][None]) for b in range(B) for t in range(T)])
        close(bug07_sequence_loss(logits, targets), one_by_one.mean())


def test_bug08():
    p = bug08_probabilities(torch.randn(3, 6))
    close(p.sum(dim=1), torch.ones(3))


def test_bug09():
    x = torch.tensor([[[1.0], [3.0], [100.0]], [[5.0], [100.0], [100.0]]])
    mask = torch.tensor([[True, True, False], [True, False, False]])
    close(bug09_mean_without_padding(x, mask), torch.tensor([[2.0], [5.0]]))


def test_bug09_row_with_only_padding():
    assert torch.isfinite(bug09_mean_without_padding(torch.ones(1, 3, 2), torch.zeros(1, 3, dtype=torch.bool))).all()


def test_bug10():
    a, b = torch.randn(4, 3), torch.randn(4, 3)
    close(bug10_pair_scores(a, b), torch.stack([a[i].dot(b[i]) for i in range(4)]))


def test_gradients_still_flow():
    a = torch.randn(2, 3, requires_grad=True)
    bug10_pair_scores(a, a).sum().backward()
    assert a.grad is not None
