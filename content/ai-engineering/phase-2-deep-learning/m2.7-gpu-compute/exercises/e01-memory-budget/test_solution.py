import pytest
from solution import human, inference_bytes, largest_batch, training_budget, weight_bytes


def test_weight_bytes():
    assert [weight_bytes(1000, t) for t in ("float32", "float16", "bfloat16", "int8")] == [4000, 2000, 2000, 1000]
    with pytest.raises(ValueError):
        weight_bytes(1, "float31")


def test_budget_with_adam():
    b = training_budget(1_000, 50, 8, "adam")
    assert b == {"weights": 4000, "gradients": 4000, "optimizer": 8000, "activations": 1600, "total": 17600}


def test_a_billion_parameters_need_16_gb_before_the_first_example():
    assert training_budget(10**9, 10**6, 0, "adam")["total"] == 16 * 10**9


def test_other_optimizers():
    assert training_budget(1000, 0, 1, "sgd")["optimizer"] == 0
    assert training_budget(1000, 0, 1, "momentum")["optimizer"] == 4000
    with pytest.raises(ValueError):
        training_budget(1000, 0, 1, "adma")


def test_mixed_precision():
    b = training_budget(1_000, 50, 8, "adam", mixed=True)
    assert (b["weights"], b["gradients"], b["optimizer"], b["activations"]) == (6000, 4000, 8000, 800)


def test_mixed_precision_can_need_more():
    small_batch = [training_budget(10**6, 1000, 4, "adam", m)["total"] for m in (False, True)]
    large_batch = [training_budget(10**6, 1000, 4000, "adam", m)["total"] for m in (False, True)]
    assert small_batch[1] > small_batch[0] and large_batch[1] < large_batch[0]


def test_largest_batch_fits_and_one_more_does_not():
    for mixed in (False, True):
        n = largest_batch(8 * 10**9, 50 * 10**6, 3 * 10**6, "adam", mixed)
        limit = 0.9 * 8 * 10**9
        assert training_budget(50 * 10**6, 3 * 10**6, n, "adam", mixed)["total"] <= limit
        assert training_budget(50 * 10**6, 3 * 10**6, n + 1, "adam", mixed)["total"] > limit
        assert isinstance(n, int)


def test_when_nothing_fits():
    assert largest_batch(10**9, 10**9, 1000, "adam") == 0


def test_reserve():
    assert largest_batch(1000, 0, 1, "sgd", reserve=0) == 250 and largest_batch(1000, 0, 1, "sgd", reserve=0.2) == 200


def test_inference():
    assert inference_bytes(7 * 10**9, "float16") == 16_800_000_000 and isinstance(inference_bytes(7, "int8"), int)


def test_human():
    assert [human(n) for n in (0, 512, 1500, 23_400_000_000)] == ["0 B", "512 B", "1.5 KB", "23.4 GB"]
    assert human(999_999) == "1.0 MB" and human(5 * 10**15) == "5000.0 TB"
