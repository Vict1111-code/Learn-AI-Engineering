import os
import secrets


def new_seed() -> bytes:
    return secrets.token_bytes(32)


def save_key(path, seed: bytes) -> None:
    """For the owner only, and never over an existing file."""
    if len(seed) != 32:
        raise ValueError("a seed has exactly 32 bytes")
    handle = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(handle, "w") as f:
        f.write(seed.hex() + "\n")


def load_key(path) -> bytes:
    """ValueError with the path, and without the content, if it is not a key."""
    with open(path, "rb") as f:
        text = f.read()
    try:
        seed = bytes.fromhex(text.decode("ascii").strip())
    except ValueError:
        seed = b""
    if len(seed) != 32:
        raise ValueError(f"{path} is not a key file")
    return seed
