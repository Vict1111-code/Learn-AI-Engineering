def to_units(text: str, decimals: int) -> int:
    clean = text.replace(",", "")
    whole, _, fraction = clean.partition(".")
    if not whole.isdigit() or (fraction and not fraction.isdigit()) or (clean.endswith(".")):
        raise ValueError(f"not an amount: {text!r}")
    if len(fraction) > decimals:
        raise ValueError(f"{text} has more than {decimals} decimals")
    units = int(whole) * 10**decimals + int(fraction.ljust(decimals, "0") or "0")
    if units == 0:
        raise ValueError("an amount must be more than zero")
    return units


def show(units: int, decimals: int) -> str:
    whole, rest = divmod(units, 10**decimals)
    if not rest:
        return str(whole)
    return f"{whole}." + str(rest).zfill(decimals).rstrip("0")


def gwei(wei: int) -> str:
    return show(wei, 9)
