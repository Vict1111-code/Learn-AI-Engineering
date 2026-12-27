import hashlib
import struct

import pytest
from solution import make_header, read_header

GENESIS_MERKLE = "4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b"
GENESIS_HASH = "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f"


def genesis_bytes():
    # Built by hand, so that this test does not trust make_header.
    return struct.pack("<I", 1) + bytes(32) + bytes.fromhex(GENESIS_MERKLE)[::-1] + struct.pack("<III", 1231006505, 0x1D00FFFF, 2083236893)


def test_the_first_block_of_bitcoin():
    h = read_header(genesis_bytes())
    assert h == {"version": 1, "prev": "00" * 32, "merkle": GENESIS_MERKLE, "time": 1231006505,
                 "bits": 0x1D00FFFF, "nonce": 2083236893, "hash": GENESIS_HASH}


def test_the_hash_is_written_backwards():
    raw = hashlib.sha256(hashlib.sha256(genesis_bytes()).digest()).digest()
    assert raw.hex().startswith("6fe28c0ab6f1b3")
    assert read_header(genesis_bytes())["hash"] == raw[::-1].hex()


def test_make_header_gives_the_same_80_bytes():
    assert make_header(1, "00" * 32, GENESIS_MERKLE, 1231006505, 0x1D00FFFF, 2083236893) == genesis_bytes()


def test_there_and_back():
    raw = make_header(0x20000000, "ab" * 31 + "01", "cd" * 32, 1798000000, 0x1F0FFFFF, 4_000_000_000)
    assert len(raw) == 80
    h = read_header(raw)
    assert (h["version"], h["prev"], h["merkle"], h["time"], h["bits"], h["nonce"]) == (0x20000000, "ab" * 31 + "01", "cd" * 32, 1798000000, 0x1F0FFFFF, 4_000_000_000)
    assert raw[4] == 0x01, "the previous hash is stored with its bytes in reverse order"


def test_one_changed_nonce_changes_everything():
    a = read_header(make_header(1, "00" * 32, GENESIS_MERKLE, 1231006505, 0x1D00FFFF, 2083236893))["hash"]
    b = read_header(make_header(1, "00" * 32, GENESIS_MERKLE, 1231006505, 0x1D00FFFF, 2083236894))["hash"]
    assert a != b and not b.startswith("0000000000")


@pytest.mark.parametrize("size", [0, 79, 81, 160])
def test_only_80_bytes_are_a_header(size):
    with pytest.raises(ValueError):
        read_header(bytes(size))
