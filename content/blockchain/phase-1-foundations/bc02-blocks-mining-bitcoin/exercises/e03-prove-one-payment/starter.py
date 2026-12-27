import hashlib


def make_proof(txids: list[str], index: int) -> list[tuple[str, str]]:
    """[(sibling, "left" or "right"), ...] from the bottom to the top."""
    raise NotImplementedError


def check_proof(txid: str, proof: list[tuple[str, str]], root: str) -> bool:
    raise NotImplementedError
