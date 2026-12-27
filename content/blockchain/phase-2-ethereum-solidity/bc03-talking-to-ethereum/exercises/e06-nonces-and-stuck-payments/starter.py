def next_nonce(confirmed: int, pending: set[int]) -> int:
    raise NotImplementedError


def stuck(confirmed: int, pending: set[int]) -> list[int]:
    raise NotImplementedError


def can_replace(old: dict, new: dict) -> bool:
    raise NotImplementedError
