import hashlib

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


def check(public: str, message: bytes, signature: str) -> bool:
    """Finished. The same as in exercise 5."""
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(public)).verify(bytes.fromhex(signature), message)
    except (InvalidSignature, ValueError):
        return False
    return True


def message(cert: dict) -> bytes:
    """Finished. The bytes that the academy signs, in a short form for this exercise."""
    return f"{cert['id']}\n{cert['sha256']}\n".encode()


def judge(cert: dict, trusted: set[str]) -> str:
    """"genuine", "edited" or "unknown signer"."""
    raise NotImplementedError


def sort_all(certificates: list[dict], trusted: set[str]) -> dict[str, list[str]]:
    raise NotImplementedError
