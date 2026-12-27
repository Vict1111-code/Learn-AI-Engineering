import hashlib
from pathlib import Path


def fingerprint(path) -> str:
    """SHA-256 of a file, read in pieces."""
    raise NotImplementedError


def make_list(folder) -> dict[str, str]:
    raise NotImplementedError


def compare(old: dict[str, str], folder) -> dict[str, list]:
    """{"changed": [...], "missing": [...], "new": [...], "renamed": [(old name, new name), ...]}"""
    raise NotImplementedError
