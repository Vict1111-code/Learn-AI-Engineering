import pytest
import torch
from solution import evaluate, fit, train_one_epoch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

CE = nn.CrossEntropyLoss()


def data(n=90, batch=32, seed=0):
    g = torch.Generator().manual_seed(seed)
    x = torch.randn(n, 2, generator=g)
    return DataLoader(TensorDataset(x, (x[:, 0] * x[:, 1] > 0).long()), batch_size=batch)      # last batch is smaller


def net(*extra):
    torch.manual_seed(0)
    return nn.Sequential(nn.Linear(2, 32), nn.ReLU(), *extra, nn.Linear(32, 2))


def copy_of(m):
    return {k: v.clone() for k, v in m.state_dict().items()}


def same(a, b):
    return all(torch.equal(a[k], b[k]) for k in a)


def test_one_epoch_equals_steps_by_hand():
    a, b = net(), net()
    train_one_epoch(a, data(), CE, torch.optim.SGD(a.parameters(), 0.1))
    opt = torch.optim.SGD(b.parameters(), 0.1)
    for x, y in data():
        opt.zero_grad()
        CE(b(x), y).backward()
        opt.step()
    assert same(a.state_dict(), b.state_dict())


def test_mean_loss_counts_examples_not_batches():
    m = net()
    loss = train_one_epoch(m, data(), CE, torch.optim.SGD(m.parameters(), 0.0))
    x, y = data().dataset.tensors
    assert isinstance(loss, float) and loss == pytest.approx(CE(m(x), y).item(), abs=1e-5)
    assert evaluate(m, data(), CE)[0] == pytest.approx(CE(m(x), y).item(), abs=1e-5)


def test_clipping_limits_the_step():
    m = net()
    before = copy_of(m)
    train_one_epoch(m, data(n=32), lambda o, y: 1000 * CE(o, y), torch.optim.SGD(m.parameters(), 1.0), clip=0.5)
    moved = torch.sqrt(sum(((m.state_dict()[k] - before[k]) ** 2).sum() for k in before)).item()
    assert moved == pytest.approx(0.5, abs=1e-3)


def test_training_mode_is_used():
    m = net(nn.Dropout(0.5)).eval()
    train_one_epoch(m, data(), CE, torch.optim.SGD(m.parameters(), 0.1))
    assert m.training


def test_evaluate_accuracy():
    m = net()
    x, y = data().dataset.tensors
    assert evaluate(m, data(), CE)[1] == pytest.approx((m(x).argmax(1) == y).float().mean().item())


def test_evaluate_uses_eval_mode_and_changes_nothing():
    m = net(nn.BatchNorm1d(32), nn.Dropout(0.5))
    before = copy_of(m)
    one, two = evaluate(m, data(), CE), evaluate(m, data(), CE)
    assert one == two and same(before, copy_of(m))
    assert m.training, "the model was in training mode before, so it must be again"
    m.eval()
    evaluate(m, data(), CE)
    assert not m.training


def test_evaluate_records_no_graph():
    seen = []

    def spy(out, y):
        seen.append(out.requires_grad)
        return CE(out, y)
    evaluate(net(), data(), spy)
    assert seen and not any(seen)


def test_fit_learns_and_reports():
    m = net()
    h = fit(m, data(400), data(200, seed=1), CE, torch.optim.Adam(m.parameters(), 0.02), epochs=25)
    assert [r["epoch"] for r in h] == list(range(1, 26)) and set(h[0]) == {"epoch", "train_loss", "val_loss", "val_acc"}
    assert h[-1]["train_loss"] < h[0]["train_loss"] / 2 and max(r["val_acc"] for r in h) > 0.9


def test_the_best_weights_come_back():
    m = net()
    h = fit(m, data(60), data(200, seed=1), CE, torch.optim.Adam(m.parameters(), 0.1), epochs=40)
    best = min(r["val_loss"] for r in h)
    assert best < h[-1]["val_loss"], "this setup should overfit"
    assert evaluate(m, data(200, seed=1), CE)[0] == pytest.approx(best, abs=1e-6)


def test_patience_stops_early():
    m = net()
    h = fit(m, data(60), data(200, seed=1), CE, torch.optim.Adam(m.parameters(), 0.1), epochs=200, patience=3)
    losses = [r["val_loss"] for r in h]
    assert len(h) < 200 and losses.index(min(losses)) == len(h) - 4
