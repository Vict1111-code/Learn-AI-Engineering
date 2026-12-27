import hashlib
import struct


def hash_number(header: bytes) -> int:
    return int.from_bytes(hashlib.sha256(hashlib.sha256(header).digest()).digest(), "little")


def mine(prefix: bytes, target: int, start: int = 0, budget: int = 1_000_000) -> int | None:
    """The first nonce from start whose header hash is at or below target, or None."""
    for nonce in range(start, min(start + budget, 2**32)):
        if hash_number(prefix + struct.pack("<I", nonce)) <= target:
            return nonce
    return None
