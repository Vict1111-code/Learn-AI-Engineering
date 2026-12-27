def target_from_bits(bits: int) -> int:
    """Finished. The target of exercise 4."""
    size, mantissa = bits >> 24, bits & 0x007FFFFF
    return mantissa >> 8 * (3 - size) if size <= 3 else mantissa << 8 * (size - 3)


def best_tip(blocks: dict, arrival: list[str]) -> str:
    raise NotImplementedError


def reorg(blocks: dict, old_tip: str, new_tip: str) -> tuple[list[str], list[str]]:
    raise NotImplementedError


def back_to_mempool(blocks: dict, undo: list[str], redo: list[str]) -> list[str]:
    raise NotImplementedError
