import pytest
from solution import blocks_needed, bytes_per_token, paged_waste, reserved_waste, users_that_fit

GIB = 2 ** 30


def test_bytes_per_token():
    assert bytes_per_token(40, 8, 128) == 163_840
    assert bytes_per_token(30, 3, 64, bytes_per_number=4) == 46_080


def test_reserving_the_maximum_wastes_most_of_it():
    lengths = [300, 120, 900, 64, 4096]
    assert reserved_waste(lengths, 4096) == pytest.approx(1 - 5480 / 20480)
    with pytest.raises(ValueError):
        reserved_waste([5000], 4096)
    with pytest.raises(ValueError):
        reserved_waste([], 4096)


def test_blocks():
    assert [blocks_needed(n, 16) for n in [0, 1, 16, 17, 4096]] == [0, 1, 1, 2, 256]
    with pytest.raises(ValueError):
        blocks_needed(10, 0)


def test_pages_waste_little():
    lengths = [300, 120, 900, 64, 4096]
    waste = paged_waste(lengths, 16)
    assert waste == pytest.approx(1 - 5480 / (5504))
    assert waste < 0.01 < reserved_waste(lengths, 4096)
    assert paged_waste([20], 512) == pytest.approx(1 - 20 / 512)
    assert paged_waste([], 16) == 0.0 and paged_waste([0, 0], 16) == 0.0


def test_how_many_users_fit():
    per = bytes_per_token(40, 8, 128)
    assert users_that_fit(16 * GIB, per, 4096) == 25
    assert users_that_fit(16 * GIB, per, 300) == 349
    assert users_that_fit(16 * GIB, per, 300, block_size=16) == 344
    assert users_that_fit(1000, 100, 11) == 0
