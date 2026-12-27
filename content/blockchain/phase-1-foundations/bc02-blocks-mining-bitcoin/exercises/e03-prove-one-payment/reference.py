import hashlib


def sha256d(b: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def make_proof(txids: list[str], index: int) -> list[tuple[str, str]]:
    """[(sibling, "left" or "right"), ...] from the bottom to the top."""
    if not 0 <= index < len(txids):
        raise IndexError(index)
    level, proof = [bytes.fromhex(t)[::-1] for t in txids], []
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        sibling = index ^ 1
        proof.append((level[sibling][::-1].hex(), "left" if sibling < index else "right"))
        level = [sha256d(level[i] + level[i + 1]) for i in range(0, len(level), 2)]
        index //= 2
    return proof


def check_proof(txid: str, proof: list[tuple[str, str]], root: str) -> bool:
    h = bytes.fromhex(txid)[::-1]
    for sibling, side in proof:
        s = bytes.fromhex(sibling)[::-1]
        h = sha256d(s + h) if side == "left" else sha256d(h + s)
    return h[::-1].hex() == root
