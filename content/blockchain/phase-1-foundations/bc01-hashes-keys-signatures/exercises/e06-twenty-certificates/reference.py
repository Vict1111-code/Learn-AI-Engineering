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
    if cert["key"].lower() not in {k.lower() for k in trusted}:
        return "unknown signer"
    if not check(cert["key"], message(cert), cert["signature"]):
        return "edited"
    if hashlib.sha256(cert["pdf"]).hexdigest() != cert["sha256"]:
        return "edited"
    return "genuine"


def sort_all(certificates: list[dict], trusted: set[str]) -> dict[str, list[str]]:
    result = {"genuine": [], "edited": [], "unknown signer": []}
    for cert in certificates:
        result[judge(cert, trusted)].append(cert["id"])
    return result
