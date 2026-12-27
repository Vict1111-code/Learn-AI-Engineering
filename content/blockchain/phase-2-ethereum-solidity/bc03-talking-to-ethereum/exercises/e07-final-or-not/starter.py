def status(number: int, block_hash: str, chain: dict) -> str:
    raise NotImplementedError


def seconds_to_final(number: int, chain: dict) -> int:
    raise NotImplementedError


def take_back(credited: list[tuple[str, int, str]], chain: dict) -> list[str]:
    raise NotImplementedError
