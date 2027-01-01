import pytest

from solution import BlockAllocator, reserved_waste


def test_blocks_are_taken_as_the_sequence_grows():
    a = BlockAllocator(total_blocks=10, block_size=16)
    assert a.add("s1", 20)                         # 2 blocks
    assert a.free_blocks() == 8
    assert a.append("s1", 12)                      # 32 tokens: still 2 blocks
    assert a.free_blocks() == 8
    assert a.append("s1")                          # 33 tokens: a third block
    assert a.free_blocks() == 7
    assert a.wasted_slots() == 15


def test_a_full_gpu_refuses_and_changes_nothing():
    a = BlockAllocator(total_blocks=3, block_size=16)
    assert a.add("s1", 32)
    assert not a.add("s2", 17)                     # needs 2, only 1 free
    assert "s2" not in a.tokens and a.free_blocks() == 1
    assert a.add("s2", 16)
    assert not a.append("s1")                      # s1 needs a third block, none left
    assert a.tokens["s1"] == 32 and a.free_blocks() == 0


def test_release_gives_the_blocks_back():
    a = BlockAllocator(total_blocks=4, block_size=16)
    a.add("s1", 40)
    assert a.release("s1") == 3
    assert a.free_blocks() == 4 and a.wasted_slots() == 0
    assert a.release("never-added") == 0


def test_bad_calls():
    a = BlockAllocator(total_blocks=4)
    a.add("s1", 5)
    with pytest.raises(ValueError):
        a.add("s1", 5)
    with pytest.raises(ValueError):
        a.add("s2", 0)
    with pytest.raises(KeyError):
        a.append("ghost")


def test_paging_wastes_far_less_than_reserving():
    lengths = [310, 95, 1210, 40, 522, 61, 880, 150]       # tokens of eight live sequences
    a = BlockAllocator(total_blocks=1000, block_size=16)
    for i, n in enumerate(lengths):
        assert a.add(f"s{i}", n)
    assert a.wasted_slots() == 44
    assert reserved_waste(lengths, max_len=4096) == 29500
    assert a.free_blocks() == 1000 - 207


def test_block_size_trades_waste_for_bookkeeping():
    small, big = BlockAllocator(1000, block_size=8), BlockAllocator(1000, block_size=64)
    for i, n in enumerate([310, 95, 1210, 40]):
        small.add(i, n)
        big.add(i, n)
    assert small.wasted_slots() < big.wasted_slots()
