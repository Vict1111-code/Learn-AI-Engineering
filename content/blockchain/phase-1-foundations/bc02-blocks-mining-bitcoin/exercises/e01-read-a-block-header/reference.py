import hashlib
import struct


def read_header(raw: bytes) -> dict:
    """80 bytes -> {"version", "prev", "merkle", "time", "bits", "nonce", "hash"}; hashes in the order people write."""
    if len(raw) != 80:
        raise ValueError(f"a header has 80 bytes, not {len(raw)}")
    version, = struct.unpack("<I", raw[0:4])
    time, bits, nonce = struct.unpack("<III", raw[68:80])
    digest = hashlib.sha256(hashlib.sha256(raw).digest()).digest()
    return {"version": version, "prev": raw[4:36][::-1].hex(), "merkle": raw[36:68][::-1].hex(),
            "time": time, "bits": bits, "nonce": nonce, "hash": digest[::-1].hex()}


def make_header(version: int, prev: str, merkle: str, time: int, bits: int, nonce: int) -> bytes:
    return (struct.pack("<I", version) + bytes.fromhex(prev)[::-1] + bytes.fromhex(merkle)[::-1]
            + struct.pack("<III", time, bits, nonce))
