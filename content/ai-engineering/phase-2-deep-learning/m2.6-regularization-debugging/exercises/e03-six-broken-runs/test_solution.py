import math

import pytest
import torch
from solution import run1, run2, run3, run4, run5, run6


@pytest.fixture(autouse=True)
def one_thread():
    torch.set_num_threads(1)


def test_run1_learns():
    r = run1()
    assert r["losses"][0] > 1.0 and r["losses"][-1] < 0.3 and r["accuracy"] > 0.95


def test_run2_has_no_nan_and_learns():
    r = run2()
    assert all(math.isfinite(v) for v in r["losses"])
    assert r["losses"][-1] < 0.2 and r["accuracy"] > 0.95


def test_run3_works_for_every_batch_size():
    for batch in (8, 64, 300, 600):
        r = run3(batch=batch)
        assert max(r["losses"]) < 6 and r["accuracy"] > 0.95, f"batch size {batch}"


def test_run3_loss_does_not_depend_on_the_batch_size():
    assert run3(batch=600, steps=1)["losses"][0] == pytest.approx(run3(batch=100, steps=1)["losses"][0], abs=0.4)


def test_run4_gets_below_the_floor():
    r = run4()
    assert r["losses"][-1] < 0.1 and r["accuracy"] > 0.95


def test_run5_train_and_validation_share_no_row():
    r = run5(steps=5)
    assert not set(r["train_rows"]) & set(r["val_rows"])
    assert len(set(r["train_rows"]) | set(r["val_rows"])) == 300


def test_run5_validation_has_no_repeated_rows():
    val = run5(steps=5)["val_rows"]
    assert len(val) == len(set(val)) >= 50


def test_run5_training_is_still_balanced():
    train = run5(steps=5)["train_rows"]
    rare = sum(i < 60 for i in train) / len(train)
    assert 0.4 < rare < 0.6


def test_run5_is_honest_about_noise():
    assert run5()["balanced_accuracy"] < 0.65


def test_run6_is_as_good_on_the_server():
    r = run6()
    assert r["train_accuracy"] > 0.95 and r["server_accuracy"] > 0.95
