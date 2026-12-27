TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
HEX = set("0123456789abcdef")


def word_address(address: str) -> str:
    if not (isinstance(address, str) and address.startswith("0x") and len(address) == 42 and set(address[2:].lower()) <= HEX):
        raise ValueError(f"not an address: {address!r}")
    return "0" * 24 + address[2:].lower()


def word_uint(n: int) -> str:
    if type(n) is not int or not 0 <= n < 2**256:
        raise ValueError(f"not a uint256: {n!r}")
    return f"{n:064x}"


def call_data(selector: str, *words: str) -> str:
    return selector + "".join(words)


def address_from(word: str) -> str:
    w = word[2:].lower() if word.startswith("0x") else word.lower()
    if len(w) != 64 or not set(w) <= HEX or w[:24] != "0" * 24:
        raise ValueError(f"not a padded address: {word!r}")
    return "0x" + w[24:]


def read_transfer(log: dict) -> tuple[str, str, int]:
    topics = log.get("topics", [])
    if len(topics) != 3 or topics[0].lower() != TRANSFER:
        raise ValueError("not an ERC-20 Transfer")
    data = log.get("data", "")
    if not data.startswith("0x") or len(data) != 66 or not set(data[2:].lower()) <= HEX:
        raise ValueError("the amount must be exactly one word")
    return address_from(topics[1]), address_from(topics[2]), int(data, 16)
