import hashlib
import struct


def read_header(raw: bytes) -> dict:
    """80 bytes -> {"version", "prev", "merkle", "time", "bits", "nonce", "hash"}; hashes in the order people write."""
    raise NotImplementedError


def make_header(version: int, prev: str, merkle: str, time: int, bits: int, nonce: int) -> bytes:
    raise NotImplementedError
