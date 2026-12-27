def apply(book: dict, tx: dict, txid: str, height: int, maturity: int = 100) -> int:
    """Checks tx against the book, then changes the book and returns the fee. Raises ValueError(word) instead."""
    if not tx["inputs"]:
        raise ValueError("no-inputs")
    if any(type(o["value"]) is not int or o["value"] <= 0 for o in tx["outputs"]):
        raise ValueError("bad-value")
    seen, total_in = set(), 0
    for i in tx["inputs"]:
        point = (i["txid"], i["index"])
        if point in book["spent"] or point in seen:
            raise ValueError("double-spend")
        if point not in book["unspent"]:
            raise ValueError("missing-input")
        coin = book["unspent"][point]
        if coin["coinbase"] and height - coin["height"] < maturity:
            raise ValueError("immature-coinbase")
        if i["owner"] != coin["to"]:
            raise ValueError("wrong-owner")
        seen.add(point)
        total_in += coin["value"]
    total_out = sum(o["value"] for o in tx["outputs"])
    if total_out > total_in:
        raise ValueError("overspend")
    for point in seen:
        del book["unspent"][point]
        book["spent"].add(point)
    for k, o in enumerate(tx["outputs"]):
        book["unspent"][(txid, k)] = {"to": o["to"], "value": o["value"], "height": height, "coinbase": False}
    return total_in - total_out
