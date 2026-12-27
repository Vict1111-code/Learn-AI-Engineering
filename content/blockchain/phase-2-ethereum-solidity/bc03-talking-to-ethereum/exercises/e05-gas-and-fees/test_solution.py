import pytest
from solution import bill, next_base_fee, price

GWEI = 10**9
TARGET = 18_000_000


def test_a_block_at_the_target_keeps_the_fee():
    assert next_base_fee(10 * GWEI, TARGET, TARGET) == 10 * GWEI


def test_a_full_block_raises_it_by_an_eighth():
    assert next_base_fee(8 * GWEI, 2 * TARGET, TARGET) == 9 * GWEI


def test_an_empty_block_lowers_it_by_an_eighth():
    assert next_base_fee(8 * GWEI, 0, TARGET) == 7 * GWEI


def test_in_between():
    assert next_base_fee(10 * GWEI, 27_000_000, TARGET) == 10 * GWEI + 10 * GWEI * 9_000_000 // TARGET // 8
    assert next_base_fee(10 * GWEI, 9_000_000, TARGET) == 10 * GWEI - 625_000_000


def test_a_rise_is_at_least_one_wei():
    assert next_base_fee(7, TARGET + 1, TARGET) == 8


def test_ten_full_blocks():
    fee = GWEI
    for _ in range(10):
        fee = next_base_fee(fee, 2 * TARGET, TARGET)
    assert fee == 3_247_321_023


def test_the_tip_fits():
    assert price(20 * GWEI, 50 * GWEI, 2 * GWEI) == 22 * GWEI


def test_the_tip_is_cut_by_the_maximum():
    assert price(49 * GWEI, 50 * GWEI, 2 * GWEI) == 50 * GWEI


@pytest.mark.parametrize("args", [(51 * GWEI, 50 * GWEI, 2 * GWEI), (20 * GWEI, 50 * GWEI, 60 * GWEI)])
def test_impossible(args):
    with pytest.raises(ValueError):
        price(*args)


def test_a_plain_transfer():
    assert bill(20 * GWEI, 50 * GWEI, 2 * GWEI, 21_000) == {"paid": 462_000 * GWEI, "burned": 420_000 * GWEI, "tip": 42_000 * GWEI}


def test_what_is_burned_and_what_is_paid_add_up():
    b = bill(31 * GWEI + 7, 80 * GWEI, 3 * GWEI, 54_321)
    assert b["paid"] == b["burned"] + b["tip"]
