def to_bytes(text: str) -> bytes:
    """Hex text, as people really copy it, as bytes. ValueError if it is not hex."""
    raise NotImplementedError


def same(a: str, b: str) -> bool:
    raise NotImplementedError


def lookalikes(contacts: dict[str, str], address: str) -> list[str]:
    """Names of contacts that look like this address in a wallet, and are not it."""
    raise NotImplementedError
