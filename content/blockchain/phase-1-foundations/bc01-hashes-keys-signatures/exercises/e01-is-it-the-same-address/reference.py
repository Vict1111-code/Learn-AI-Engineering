def to_bytes(text: str) -> bytes:
    """Hex text, as people really copy it, as bytes. ValueError if it is not hex."""
    clean = "".join(text.split()).replace(":", "").lower().removeprefix("0x")
    if not clean:
        raise ValueError("there is no hex in this text")
    return bytes.fromhex(clean)


def same(a: str, b: str) -> bool:
    return to_bytes(a) == to_bytes(b)


def lookalikes(contacts: dict[str, str], address: str) -> list[str]:
    """Names of contacts that look like this address in a wallet, and are not it."""
    new = to_bytes(address)
    known = {name: to_bytes(text) for name, text in contacts.items()}
    return sorted(name for name, b in known.items() if b != new and (b[:2], b[-2:]) == (new[:2], new[-2:]))
