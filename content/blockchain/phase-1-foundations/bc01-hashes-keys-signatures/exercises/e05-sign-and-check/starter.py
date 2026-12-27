from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey


def public_key(seed: bytes) -> str:
    raise NotImplementedError


def sign(seed: bytes, message: bytes) -> str:
    raise NotImplementedError


def check(public: str, message: bytes, signature: str) -> bool:
    raise NotImplementedError
