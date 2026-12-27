def status(number: int, block_hash: str, chain: dict) -> str:
    if number > chain["latest"]:
        return "ahead"
    if (chain["hashes"].get(number) or "").lower() != block_hash.lower():
        return "gone"
    if number <= chain["finalized"]:
        return "final"
    if number <= chain["safe"]:
        return "safe"
    return "latest"


def seconds_to_final(number: int, chain: dict) -> int:
    behind = number - chain["finalized"]
    return 0 if behind <= 0 else 384 * -(-behind // 32)


def take_back(credited: list[tuple[str, int, str]], chain: dict) -> list[str]:
    return sorted(order for order, number, h in credited if status(number, h, chain) == "gone")
