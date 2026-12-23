import pytest
import torch
from solution import PumpDataset, make_loader, pad_batch
from torch.utils.data import Dataset

R, Y = [[1.0, 3.0], [5.0], [2, 2, 8, 3]], [0, 1, 0]


def test_is_a_dataset_with_a_length():
    ds = PumpDataset(R, Y)
    assert isinstance(ds, Dataset) and len(ds) == 3


def test_different_lengths_are_refused():
    with pytest.raises(ValueError):
        PumpDataset(R, [0, 1])


def test_statistics_over_all_readings():
    ds = PumpDataset(R, Y)
    assert ds.mean == pytest.approx(24 / 7)                      # not the mean of the three means
    assert ds.std == pytest.approx((116 / 7 - (24 / 7) ** 2) ** 0.5)
    assert isinstance(ds.mean, float)


def test_item_types_and_values():
    ds = PumpDataset(R, Y)
    x, y = ds[0]
    assert x.dtype == torch.float32 and x.shape == (2,)
    assert y.dtype == torch.int64 and y.shape == () and int(ds[1][1]) == 1
    assert x.tolist() == pytest.approx([(1 - ds.mean) / ds.std, (3 - ds.mean) / ds.std])


def test_validation_uses_the_training_statistics():
    val = PumpDataset([[10.0, 30.0]], [1], mean=10.0, std=5.0)
    assert val[0][0].tolist() == pytest.approx([0.0, 4.0])


def test_reading_twice_gives_the_same_item():
    ds = PumpDataset(R, Y)
    assert torch.equal(ds[2][0], ds[2][0])


def test_padding_and_mask():
    items = [(torch.tensor([1.0, 2.0]), torch.tensor(0)), (torch.tensor([3.0]), torch.tensor(1)), (torch.tensor([0.0, 4.0, 5.0]), torch.tensor(1))]
    X, mask, y = pad_batch(items)
    assert X.tolist() == [[1, 2, 0], [3, 0, 0], [0, 4, 5]]
    assert mask.dtype == torch.bool
    assert mask.tolist() == [[True, True, False], [True, False, False], [True, True, True]]     # a real reading can be 0
    assert y.tolist() == [0, 1, 1]


def test_loader_batches():
    batches = list(make_loader(PumpDataset(R, Y), batch_size=2, shuffle=False))
    assert [b[0].shape for b in batches] == [(2, 2), (1, 4)]     # padded per batch, and the small last batch is kept
    assert torch.cat([b[2] for b in batches]).tolist() == Y


def test_shuffle_is_repeatable_and_complete():
    ds = PumpDataset([[float(i)] for i in range(50)], list(range(50)))
    order = lambda seed: torch.cat([b[2] for b in make_loader(ds, 8, True, seed)]).tolist()
    assert order(1) == order(1) != order(2)
    assert sorted(order(1)) == list(range(50)) and order(1) != list(range(50))


def test_every_epoch_has_a_new_order():
    ds = PumpDataset([[float(i)] for i in range(50)], list(range(50)))
    loader = make_loader(ds, 8, True)
    one, two = (torch.cat([b[2] for b in loader]).tolist() for _ in range(2))
    assert one != two
