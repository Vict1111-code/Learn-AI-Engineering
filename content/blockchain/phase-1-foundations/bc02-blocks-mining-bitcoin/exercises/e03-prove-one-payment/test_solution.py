import hashlib

import pytest
from solution import check_proof, make_proof

BLOCK_100000 = ["8c14f0db3df150123e6f3dbbf30f8b955a8249b62ac1d1ff16284aefa3d06d87",
                "fff2525b8931402dd09222c50775608f75787bd2b87e56995a7bdd30f79702c4",
                "6359f0868171b1d194cbee1af2f16ea598ae8fad666d9b012c8ed2b79a236ec4",
                "e9a66845e05d5abc0ad04ec80f774a7e585c6e8db975962d069a522137b80c1d"]
ROOT = "f3e94742aca4b5ef85488dc37c06c3282295ffec960994b2c0d5ac2a25a95766"
SEVEN = [hashlib.sha256(bytes([i])).hexdigest() for i in range(7)]


def d(b):
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def root_of(ids):
    level = [bytes.fromhex(t)[::-1] for t in ids]
    while len(level) > 1:
        level += level[-1:] * (len(level) % 2)
        level = [d(level[i] + level[i + 1]) for i in range(0, len(level), 2)]
    return level[0][::-1].hex()


@pytest.mark.parametrize("i", range(4))
def test_every_payment_of_block_100000(i):
    proof = make_proof(BLOCK_100000, i)
    assert len(proof) == 2
    assert check_proof(BLOCK_100000[i], proof, ROOT)


def test_the_proof_for_the_third_one():
    a, b = (bytes.fromhex(t)[::-1] for t in BLOCK_100000[:2])
    assert make_proof(BLOCK_100000, 2) == [(BLOCK_100000[3], "right"), (d(a + b)[::-1].hex(), "left")]


@pytest.mark.parametrize("i", range(7))
def test_seven_transactions(i):
    proof = make_proof(SEVEN, i)
    assert len(proof) == 3 and check_proof(SEVEN[i], proof, root_of(SEVEN))


def test_the_last_of_an_odd_level_is_its_own_sibling():
    assert make_proof(SEVEN, 6)[0] == (SEVEN[6], "right")


def test_one_transaction_needs_no_proof():
    assert make_proof(SEVEN[:1], 0) == [] and check_proof(SEVEN[0], [], SEVEN[0])


def test_a_payment_that_is_not_in_the_block():
    assert not check_proof(SEVEN[0], make_proof(BLOCK_100000, 0), ROOT)


def test_a_changed_sibling_or_side_fails():
    proof = make_proof(BLOCK_100000, 1)
    assert not check_proof(BLOCK_100000[1], [(proof[0][0], "right"), proof[1]], ROOT)
    assert not check_proof(BLOCK_100000[1], [proof[0], ("00" * 32, proof[1][1])], ROOT)


def test_another_root_fails():
    assert not check_proof(BLOCK_100000[0], make_proof(BLOCK_100000, 0), root_of(SEVEN))


@pytest.mark.parametrize("i", [-1, 4])
def test_no_proof_outside_the_list(i):
    with pytest.raises(IndexError):
        make_proof(BLOCK_100000, i)
