import hashlib
import struct

from solution import hash_number, mine

GENESIS = (struct.pack("<I", 1) + bytes(32)
           + bytes.fromhex("4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b")[::-1]
           + struct.pack("<III", 1231006505, 0x1D00FFFF, 2083236893))
PREFIX = b"bc02 practice header, invented: ".ljust(76, b".")


def test_the_number_of_the_first_block():
    assert f"{hash_number(GENESIS):064x}" == "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f"


def test_the_first_block_was_really_mined():
    assert hash_number(GENESIS) <= 0xFFFF << 208
    assert mine(GENESIS[:76], 0xFFFF << 208, start=2083236893, budget=1) == 2083236893


def first_good(target, start, budget):
    for n in range(start, start + budget):
        h = int.from_bytes(hashlib.sha256(hashlib.sha256(PREFIX + struct.pack("<I", n)).digest()).digest(), "little")
        if h <= target:
            return n
    return None


def test_the_first_good_nonce_is_returned():
    target = 1 << 248                        # about one try in 256
    nonce = mine(PREFIX, target)
    assert nonce == first_good(target, 0, 5000) and nonce is not None
    assert hash_number(PREFIX + struct.pack("<I", nonce)) <= target


def test_start_after_a_good_one():
    target = 1 << 248
    first = mine(PREFIX, target)
    assert mine(PREFIX, target, start=first + 1) == first_good(target, first + 1, 5000)


def test_the_budget_is_respected():
    target = 1 << 248
    first = mine(PREFIX, target)
    assert mine(PREFIX, target, budget=first) is None
    assert mine(PREFIX, target, budget=first + 1) == first


def test_exactly_at_the_target_is_good_enough():
    h = hash_number(PREFIX + struct.pack("<I", 7))
    assert mine(PREFIX, h, start=7, budget=1) == 7
    assert mine(PREFIX, h - 1, start=7, budget=1) is None


def test_the_nonce_has_only_four_bytes():
    assert mine(PREFIX, 2**256, start=2**32 - 1, budget=10) == 2**32 - 1
    assert mine(PREFIX, 0, start=2**32 - 3, budget=100) is None
