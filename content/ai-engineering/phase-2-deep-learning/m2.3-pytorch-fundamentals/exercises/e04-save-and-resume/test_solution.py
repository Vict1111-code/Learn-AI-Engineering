import os

import pytest
import torch
from solution import freeze, load_checkpoint, save_checkpoint
from torch import nn

X = torch.randn(64, 4, generator=torch.Generator().manual_seed(0))
Y = (X.sum(dim=1) > 0).long()


def make(seed=0):
    torch.manual_seed(seed)
    m = nn.Sequential(nn.Linear(4, 16), nn.ReLU(), nn.Dropout(0.3), nn.Linear(16, 2))
    return m, torch.optim.Adam(m.parameters(), 0.01)


def train(m, opt, epochs):
    m.train()
    for _ in range(epochs):
        for i in torch.randperm(64).split(16):
            opt.zero_grad()
            nn.functional.cross_entropy(m(X[i]), Y[i]).backward()
            opt.step()


def test_resume_is_identical_to_never_stopping(tmp_path):
    a, opt = make()
    train(a, opt, 4)
    b, opt = make()
    train(b, opt, 2)
    save_checkpoint(tmp_path / "ck.pt", b, opt, 2)
    c, opt = make(seed=99)
    assert load_checkpoint(tmp_path / "ck.pt", c, opt) == 2
    train(c, opt, 2)
    assert all(torch.equal(v, c.state_dict()[k]) for k, v in a.state_dict().items())


def test_loading_only_the_weights(tmp_path):
    m, opt = make()
    train(m, opt, 1)
    save_checkpoint(tmp_path / "ck.pt", m, opt, 1)
    other, _ = make(seed=5)
    torch.manual_seed(123)
    expected = torch.rand(3)
    torch.manual_seed(123)
    load_checkpoint(tmp_path / "ck.pt", other)
    assert torch.equal(torch.rand(3), expected), "the random state must not change"
    assert torch.equal(other[0].weight, m[0].weight)


def test_no_temporary_files_are_left(tmp_path):
    m, opt = make()
    save_checkpoint(tmp_path / "ck.pt", m, opt, 1)
    save_checkpoint(tmp_path / "ck.pt", m, opt, 2)
    assert os.listdir(tmp_path) == ["ck.pt"] and load_checkpoint(tmp_path / "ck.pt", m, opt) == 2


def test_a_crash_while_saving_keeps_the_old_file(tmp_path, monkeypatch):
    m, opt = make()
    path = tmp_path / "ck.pt"
    save_checkpoint(path, m, opt, 1)

    def broken(obj, f, *a, **k):
        with (open(f, "wb") if isinstance(f, (str, os.PathLike)) else f) as h:
            h.write(b"half a file")
        raise OSError("disk full")
    monkeypatch.setattr(torch, "save", broken)
    with pytest.raises(OSError):
        save_checkpoint(path, m, opt, 2)
    monkeypatch.undo()
    assert load_checkpoint(path, m, opt) == 1


def test_wrong_model_is_refused(tmp_path):
    m, opt = make()
    save_checkpoint(tmp_path / "ck.pt", m, opt, 1)
    with pytest.raises(RuntimeError):
        load_checkpoint(tmp_path / "ck.pt", nn.Linear(4, 2))


def test_freeze_counts_and_stops_learning():
    m, _ = make()
    assert freeze(m, "0.") == 16 * 2 + 2
    before = m[0].weight.clone()
    opt = torch.optim.SGD([p for p in m.parameters() if p.requires_grad], 0.1)
    train(m, opt, 1)
    assert torch.equal(m[0].weight, before) and m[3].weight.requires_grad


def test_freeze_reports_a_typo():
    with pytest.raises(ValueError):
        freeze(make()[0], "encodr.")
