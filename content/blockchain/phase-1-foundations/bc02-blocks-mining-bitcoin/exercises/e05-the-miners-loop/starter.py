import hashlib
import struct


def hash_number(header: bytes) -> int:
    raise NotImplementedError


def mine(prefix: bytes, target: int, start: int = 0, budget: int = 1_000_000) -> int | None:
    """The first nonce from start whose header hash is at or below target, or None."""
    raise NotImplementedError
