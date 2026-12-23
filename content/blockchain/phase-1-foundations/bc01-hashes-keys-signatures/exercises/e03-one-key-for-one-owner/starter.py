import os
import secrets


def new_seed() -> bytes:
    raise NotImplementedError


def save_key(path, seed: bytes) -> None:
    """For the owner only, and never over an existing file."""
    raise NotImplementedError


def load_key(path) -> bytes:
    """ValueError with the path, and without the content, if it is not a key."""
    raise NotImplementedError
