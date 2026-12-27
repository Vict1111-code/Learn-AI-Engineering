def target_from_bits(bits: int) -> int:
    """Finished. The target of exercise 4."""
    size, mantissa = bits >> 24, bits & 0x007FFFFF
    return mantissa >> 8 * (3 - size) if size <= 3 else mantissa << 8 * (size - 3)


def best_tip(blocks: dict, arrival: list[str]) -> str:
    total = {}

    def chain_work(h):
        if h not in total:
            parent = blocks[h]["parent"]
            total[h] = (chain_work(parent) if parent else 0) + 2**256 // (target_from_bits(blocks[h]["bits"]) + 1)
        return total[h]

    best = arrival[0]
    for h in arrival[1:]:
        if chain_work(h) > chain_work(best):        # strictly more: the first of equals stays
            best = h
    return best


def ancestors(blocks: dict, h: str) -> list[str]:
    path = []
    while h:
        path.append(h)
        h = blocks[h]["parent"]
    return path


def reorg(blocks: dict, old_tip: str, new_tip: str) -> tuple[list[str], list[str]]:
    new_side = ancestors(blocks, new_tip)
    keep = set(new_side)
    undo = []
    for h in ancestors(blocks, old_tip):
        if h in keep:
            return undo, new_side[:new_side.index(h)][::-1]
        undo.append(h)
    return undo, new_side[::-1]


def back_to_mempool(blocks: dict, undo: list[str], redo: list[str]) -> list[str]:
    again = {t for h in redo for t in blocks[h]["txs"]}
    return [t for h in reversed(undo) for t in blocks[h]["txs"][1:] if t not in again]
