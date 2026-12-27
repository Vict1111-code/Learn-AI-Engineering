TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"


def word_address(address: str) -> str:
    raise NotImplementedError


def word_uint(n: int) -> str:
    raise NotImplementedError


def call_data(selector: str, *words: str) -> str:
    raise NotImplementedError


def read_transfer(log: dict) -> tuple[str, str, int]:
    raise NotImplementedError
