def next_nonce(confirmed: int, pending: set[int]) -> int:
    n = confirmed
    while n in pending:
        n += 1
    return n


def stuck(confirmed: int, pending: set[int]) -> list[int]:
    gap = next_nonce(confirmed, pending)
    return sorted(n for n in pending if n > gap)


def can_replace(old: dict, new: dict) -> bool:
    return (new["nonce"] == old["nonce"]
            and new["max_fee"] >= old["max_fee"] * 110 // 100
            and new["max_priority"] >= old["max_priority"] * 110 // 100)
