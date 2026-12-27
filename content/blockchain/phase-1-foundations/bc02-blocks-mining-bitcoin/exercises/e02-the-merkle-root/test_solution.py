import hashlib

import pytest
from solution import merkle_root

BLOCK_100000 = ["8c14f0db3df150123e6f3dbbf30f8b955a8249b62ac1d1ff16284aefa3d06d87",
                "fff2525b8931402dd09222c50775608f75787bd2b87e56995a7bdd30f79702c4",
                "6359f0868171b1d194cbee1af2f16ea598ae8fad666d9b012c8ed2b79a236ec4",
                "e9a66845e05d5abc0ad04ec80f774a7e585c6e8db975962d069a522137b80c1d"]


def d(b):
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def test_block_100000():
    assert merkle_root(BLOCK_100000) == "f3e94742aca4b5ef85488dc37c06c3282295ffec960994b2c0d5ac2a25a95766"


def test_one_transaction_is_its_own_root():
    assert merkle_root(BLOCK_100000[:1]) == BLOCK_100000[0]


def test_two_transactions():
    a, b = (bytes.fromhex(t)[::-1] for t in BLOCK_100000[:2])
    assert merkle_root(BLOCK_100000[:2]) == d(a + b)[::-1].hex()


def test_an_odd_level_copies_the_last_one():
    ids = BLOCK_100000[:3]
    a, b, c = (bytes.fromhex(t)[::-1] for t in ids)
    assert merkle_root(ids) == d(d(a + b) + d(c + c))[::-1].hex()


def test_three_and_four_with_a_copy_give_the_same_root():
    assert merkle_root(BLOCK_100000[:3]) == merkle_root(BLOCK_100000[:3] + BLOCK_100000[2:3])


def test_five_transactions_need_a_copy_on_two_levels():
    ids = [hashlib.sha256(bytes([i])).hexdigest() for i in range(5)]
    x = [bytes.fromhex(t)[::-1] for t in ids]
    level2 = [d(x[0] + x[1]), d(x[2] + x[3]), d(x[4] + x[4])]
    assert merkle_root(ids) == d(d(level2[0] + level2[1]) + d(level2[2] + level2[2]))[::-1].hex()


def test_the_order_matters():
    assert merkle_root(BLOCK_100000) != merkle_root(BLOCK_100000[::-1])


def test_the_list_is_not_changed():
    ids = BLOCK_100000[:3]
    merkle_root(ids)
    assert len(ids) == 3


def test_an_empty_block_does_not_exist():
    with pytest.raises(ValueError):
        merkle_root([])
