import pytest
from solution import bits_from_target, retarget, target_from_bits, work

GENESIS_TARGET = 0xFFFF << 208


def test_the_first_target_of_bitcoin():
    assert target_from_bits(0x1D00FFFF) == GENESIS_TARGET
    assert f"{GENESIS_TARGET:064x}" == "00000000ffff" + "0" * 52


def test_block_100000():
    assert target_from_bits(0x1B04864C) == 0x04864C << 8 * 24


def test_small_sizes_shift_right():
    assert target_from_bits(0x01120000) == 0x12
    assert target_from_bits(0x02123400) == 0x1234
    assert target_from_bits(0x03123456) == 0x123456


@pytest.mark.parametrize("bits", [0x1D80FFFF, 0x1D000000, 0x04800000])
def test_negative_or_zero_is_no_target(bits):
    assert target_from_bits(bits) is None


@pytest.mark.parametrize("bits", [0x1D00FFFF, 0x1B04864C, 0x1F0FFFFF, 0x170331DB, 0x03123456])
def test_there_and_back(bits):
    assert bits_from_target(target_from_bits(bits)) == bits


def test_a_high_bit_needs_one_more_byte():
    assert bits_from_target(0x80) == 0x02008000
    assert bits_from_target(0xFF << 200) == 0x1B00FF00
    assert target_from_bits(bits_from_target(0x80)) == 0x80


def test_bits_keep_only_three_bytes():
    assert bits_from_target(0x123456789A) == 0x05123456


def test_work_of_the_first_block():
    assert work(GENESIS_TARGET) == 0x100010001


def test_a_quarter_of_the_target_is_four_times_the_work():
    t = target_from_bits(0x1F0FFFFF)
    assert 3.99 < work(t // 4) / work(t) < 4.01


def test_exactly_two_weeks_keeps_the_target():
    assert retarget(0x1B04864C, 1_209_600) == 0x1B04864C


def test_twice_as_fast_halves_the_target():
    assert target_from_bits(retarget(0x1B04864C, 604_800)) == (0x04864C << 192) // 2


def three_bytes(t):
    """What is left of a target after it went through bits: its first three bytes."""
    size = (t.bit_length() + 7) // 8
    return (t >> 8 * (size - 3)) << 8 * (size - 3)


def test_never_more_than_four_times():
    quick, slow = retarget(0x1B04864C, 1), retarget(0x1B04864C, 10 * 365 * 86400)
    assert target_from_bits(quick) == three_bytes((0x04864C << 192) // 4)
    assert target_from_bits(slow) == three_bytes((0x04864C << 192) * 4)


def test_never_easier_than_the_limit():
    assert retarget(0x1D00FFFF, 4 * 1_209_600) == 0x1D00FFFF
    assert retarget(0x1D00FFFF, 1_000_000_000) == 0x1D00FFFF
