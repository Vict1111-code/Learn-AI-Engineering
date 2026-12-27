"""chaincheck: which blocks are real, which chain is the best one, and which deposits may be credited.

    python chaincheck.py CHAIN.json ADDRESS --now UNIXTIME --confirmations N [--json]
"""
import hashlib
import json
import struct
import sys

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


def sha256d(b: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def show(h: bytes) -> str:
    """Bitcoin shows hashes with the bytes in reverse order."""
    return h[::-1].hex()


def target_from_bits(bits: int) -> int | None:
    size, mantissa = bits >> 24, bits & 0x007FFFFF
    if bits & 0x00800000 or mantissa == 0:
        return None                                   # negative or zero: not a target
    return mantissa >> 8 * (3 - size) if size <= 3 else mantissa << 8 * (size - 3)


def work(target: int) -> int:
    return 2**256 // (target + 1)


def tx_bytes(tx: dict) -> bytes:
    lines = ["tx-v1"]
    if "coinbase" in tx:
        lines.append(f"coinbase {tx['coinbase']}")
    lines += [f"in {i['txid']} {i['index']}" for i in tx.get("inputs", [])]
    lines += [f"out {o['to']} {o['value']}" for o in tx["outputs"]]
    return ("\n".join(lines) + "\n").encode()


def txid(tx: dict) -> bytes:
    return sha256d(tx_bytes(tx))                      # the keys and signatures are not part of it


def wtxid(tx: dict) -> bytes:
    """The fingerprint of everything, signatures too. The header commits to these, so nobody can swap a signature."""
    witness = "".join(f"witness {i['key']} {i['sig']}\n" for i in tx.get("inputs", []))
    return sha256d(tx_bytes(tx) + witness.encode())


def merkle_root(ids: list[bytes]) -> bytes:
    level = list(ids)
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [sha256d(level[i] + level[i + 1]) for i in range(0, len(level), 2)]
    return level[0]


def address(key_hex: str) -> str:
    return hashlib.sha256(bytes.fromhex(key_hex)).digest()[:20].hex()


def signature_ok(key_hex: str, sig_hex: str, message: bytes) -> bool:
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(key_hex)).verify(bytes.fromhex(sig_hex), message)
        return True
    except (ValueError, InvalidSignature):
        return False


def parse_header(raw: str) -> dict | None:
    try:
        b = bytes.fromhex(raw)
    except (TypeError, ValueError):
        return None
    if len(b) != 80:
        return None
    version, = struct.unpack("<I", b[:4])
    t, bits, nonce = struct.unpack("<III", b[68:80])
    return {"hash": sha256d(b), "version": version, "prev": b[4:36], "merkle": b[36:68], "time": t, "bits": bits, "nonce": nonce}


def apply_transactions(txs, height, utxos, spent, params) -> str | None:
    """Checks every transaction against the coins of this branch and changes utxos and spent. None means all good."""
    if not txs or "coinbase" not in txs[0] or any("coinbase" in t for t in txs[1:]):
        return "bad-coinbase"
    if txs[0]["coinbase"] != height or txs[0].get("inputs"):
        return "bad-coinbase"
    fees = 0
    for n, tx in enumerate(txs):
        if any(type(o.get("value")) is not int or o["value"] <= 0 for o in tx["outputs"]) or not tx["outputs"]:
            return "bad-value"
        message, total_in = tx_bytes(tx), 0
        for i in ([] if n == 0 else tx["inputs"]):
            point = (i["txid"], i["index"])
            if point in spent:
                return "double-spend"
            if point not in utxos:
                return "missing-input"
            coin = utxos[point]
            if coin["coinbase"] and height - coin["height"] < params["maturity"]:
                return "immature-coinbase"
            if address(i["key"]) != coin["to"]:
                return "wrong-owner"
            if not signature_ok(i["key"], i["sig"], message):
                return "bad-signature"
            total_in += coin["value"]
            del utxos[point]
            spent.add(point)
        if n and not tx["inputs"]:
            return "missing-input"
        total_out = sum(o["value"] for o in tx["outputs"])
        if n:
            if total_out > total_in:
                return "overspend"
            fees += total_in - total_out
        for k, o in enumerate(tx["outputs"]):
            utxos[(show(txid(tx)), k)] = {"to": o["to"], "value": o["value"], "height": height, "coinbase": n == 0}
    subsidy = params["subsidy"] >> (height // params["halving"])
    if sum(o["value"] for o in txs[0]["outputs"]) > subsidy + fees:
        return "bad-coinbase"
    return None


def check_chain(chain: dict, now: int) -> dict:
    params = chain["params"]
    limit = target_from_bits(int(params["pow_limit"], 16))
    blocks, rejected = {}, {}            # blocks: hash -> state of the branch that ends there
    for position, b in enumerate(chain["blocks"]):
        h = parse_header(b.get("header"))
        if h is None:
            rejected[f"#{position}"] = "bad-header"     # no hash without a header: name it by its place in the file
            continue
        name = show(h["hash"])
        if name in blocks or name in rejected:
            continue
        target = target_from_bits(h["bits"])
        if target is None or target > limit:
            rejected[name] = "bad-bits"
            continue
        if int.from_bytes(h["hash"], "little") > target:
            rejected[name] = "bad-pow"
            continue
        parent_name = show(h["prev"])
        if h["prev"] == bytes(32) and position == 0:
            parent = {"height": -1, "work": 0, "times": [], "utxos": {}, "spent": set(), "path": []}
        elif parent_name in rejected:
            rejected[name] = "bad-parent"
            continue
        elif parent_name not in blocks:
            rejected[name] = "unknown-parent"
            continue
        else:
            parent = blocks[parent_name]
        times = parent["times"][-11:]
        if times and h["time"] <= sorted(times)[len(times) // 2]:
            rejected[name] = "bad-time"
            continue
        if h["time"] > now + params["max_future"]:
            rejected[name] = "too-new"
            continue
        txs = b.get("txs") or []
        if not txs or merkle_root([wtxid(t) for t in txs]) != h["merkle"]:
            rejected[name] = "bad-merkle"
            continue
        utxos, spent, height = dict(parent["utxos"]), set(parent["spent"]), parent["height"] + 1
        problem = apply_transactions(txs, height, utxos, spent, params)
        if problem:
            rejected[name] = problem
            continue
        blocks[name] = {"height": height, "work": parent["work"] + work(target), "times": parent["times"] + [h["time"]],
                        "utxos": utxos, "spent": spent, "path": parent["path"] + [(name, txs)]}
    if not blocks:
        return {"tip": None, "height": -1, "rejected": rejected, "path": []}
    best = max(blocks, key=lambda n: blocks[n]["work"])    # max keeps the first of equals: the first one seen
    return {"tip": best, "height": blocks[best]["height"], "rejected": rejected, "path": blocks[best]["path"]}


def deposits(chain: dict, result: dict, to: str, needed: int) -> list[dict]:
    depth = {}
    for height, (_, txs) in enumerate(result["path"]):
        for tx in txs:
            depth[show(txid(tx))] = result["height"] - height + 1
    found = {}
    for b in chain["blocks"]:
        for tx in b.get("txs") or []:
            for k, o in enumerate(tx.get("outputs", [])):
                if o.get("to") == to:
                    t = show(txid(tx))
                    c = depth.get(t, 0)
                    decision = "credit" if c >= needed else "wait" if c else "not-in-best-chain"
                    found[(t, k)] = {"txid": t, "index": k, "value": o["value"], "confirmations": c, "decision": decision}
    return [found[k] for k in sorted(found)]


REASONS = {
    "bad-header": "the header is not 80 bytes of hex",
    "bad-bits": "its difficulty is easier than this network allows",
    "bad-pow": "its hash is above its own target: nobody did the work",
    "bad-parent": "it builds on a block that is not valid",
    "unknown-parent": "I do not know the block that it builds on",
    "bad-time": "its time is not later than the middle of the last 11 blocks",
    "too-new": "its time is more than two hours ahead; it may be fine later",
    "bad-merkle": "its transactions are not the ones that the header promises",
    "bad-coinbase": "the miner's own transaction is missing, misplaced or pays too much",
    "bad-value": "a transaction has an amount that is zero, negative or not a whole number",
    "double-spend": "it spends a coin that was already spent",
    "missing-input": "it spends a coin that never existed",
    "immature-coinbase": "it spends a miner's reward before it may be spent",
    "wrong-owner": "it spends a coin with a key that does not own it",
    "bad-signature": "a signature does not fit the transaction",
    "overspend": "a transaction pays out more than it brings in",
}


def main(argv: list[str]) -> int:
    args = [a for a in argv if a != "--json"]
    try:
        path, to = args[0], args[1]
        now = int(args[args.index("--now") + 1])
        needed = int(args[args.index("--confirmations") + 1])
        if needed < 1:
            raise ValueError
    except (IndexError, ValueError):
        print("Usage: chaincheck CHAIN.json ADDRESS --now UNIXTIME --confirmations N [--json]", file=sys.stderr)
        return 2
    try:
        with open(path, encoding="utf-8") as f:
            chain = json.load(f)
        result = check_chain(chain, now)
        found = deposits(chain, result, to, needed)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        print(f"I could not check {path}: {e}. Nothing was credited.", file=sys.stderr)
        return 2
    if "--json" in argv:
        print(json.dumps({"tip": result["tip"], "height": result["height"], "rejected": result["rejected"], "deposits": found}))
        return 0
    if result["tip"] is None:
        print("There is no valid block in this file. Credit nothing.")
        return 0
    print(f"Best chain: {result['height'] + 1} blocks, ending in {result['tip']}.")
    for name, why in result["rejected"].items():
        print(f"Refused block {name if name.startswith('#') else name[:16] + '…'}: {REASONS.get(why, why)}.")
    for d in found:
        what = {"credit": "credit it", "wait": f"wait for {needed - d['confirmations']} more blocks",
                "not-in-best-chain": "do NOT credit it: it is not in the best chain"}[d["decision"]]
        print(f"Deposit of {d['value']} in {d['txid'][:16]}…:{d['index']}, {d['confirmations']} confirmations: {what}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
