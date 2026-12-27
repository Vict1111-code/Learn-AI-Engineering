"""Makes test_data.json for the chain checker. Everything is invented: the keys come from public sentences and protect nothing.

    python make_test_data.py ../files/test_data.json
"""
import hashlib
import json
import struct
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

sys.path.insert(0, __import__("os").path.dirname(__file__))
from chaincheck import address, check_chain, deposits, merkle_root, sha256d, show, target_from_bits, tx_bytes, txid, wtxid  # noqa: E402

PARAMS = {"pow_limit": "1f0fffff", "subsidy": 5_000_000_000, "halving": 10, "maturity": 5, "max_future": 7200}
EASY, HEAVY = 0x1F0FFFFF, 0x1F03FFFF          # HEAVY needs about four times the work of EASY
T0 = 1_798_000_000


def key(name):
    k = Ed25519PrivateKey.from_private_bytes(hashlib.sha256(f"bc02 public test key: {name}".encode()).digest())
    return k, k.public_key().public_bytes_raw().hex()


POOL, POOL_PUB = key("Ikeja mining pool")
CHIDI, CHIDI_PUB = key("Chidi")
CHIDI2, CHIDI2_PUB = key("Chidi, second wallet")
STRANGER, STRANGER_PUB = key("a stranger")
_, DESK_PUB = key("Eko Exchange deposit desk")
DESK = address(DESK_PUB)


def seal(*parts):
    return hashlib.sha256("|".join(("bc02", *map(str, parts))).encode()).hexdigest()[:20]


def coinbase(height, value=None, to=POOL_PUB):
    sub = PARAMS["subsidy"] >> (height // PARAMS["halving"])
    return {"coinbase": height, "outputs": [{"to": address(to), "value": sub if value is None else value}]}


def spend(points, outputs, signer=None, signer_pub=None, sign_other=False):
    tx = {"inputs": [{"txid": t, "index": i, "key": signer_pub, "sig": ""} for t, i in points], "outputs": outputs}
    message = tx_bytes({**tx, "outputs": [{"to": "x", "value": 1}]} if sign_other else tx)
    sig = signer.sign(message).hex()
    for i in tx["inputs"]:
        i["sig"] = sig
    return tx


def out(pub_or_addr, value):
    return {"to": pub_or_addr if len(pub_or_addr) == 40 else address(pub_or_addr), "value": value}


def mine(prev, txs, t, bits=EASY, bad_pow=False, merkle_txs=None, cut=False):
    root = merkle_root([wtxid(x) for x in (merkle_txs or txs)])
    target = target_from_bits(bits)
    nonce = 0
    while True:
        header = struct.pack("<I", 1) + bytes.fromhex(prev)[::-1] + root + struct.pack("<III", t, bits, nonce)
        good = int.from_bytes(sha256d(header), "little") <= target
        if good != bad_pow:
            break
        nonce += 1
    hx = header.hex()
    return {"header": hx[:-2] if cut else hx, "txs": txs}, show(sha256d(header))


class Chain:
    def __init__(self):
        self.blocks, self.name, self.labels, self.time = [], {}, {}, {}

    def add(self, tag, parent, txs, t, label=None, **kw):
        prev = "00" * 32 if parent is None else self.name[parent]
        block, h = mine(prev, txs, t, **kw)
        self.blocks.append(block)
        self.name[tag], self.time[tag] = h, t
        if label:
            self.labels[h if not kw.get("cut") else f"#{len(self.blocks) - 1}"] = label
        return h


def main_chain():
    c = Chain()
    cb = {}
    for h in range(0, 6):                                   # block 5 goes back in time, but it is still valid
        cb[h] = coinbase(h)
        t = T0 + 600 * h if h != 5 else T0 + 600 * 4 - 300
        c.add(f"m{h}", None if h == 0 else f"m{h - 1}", [cb[h]], t, "block 5, whose time is 5 minutes before the time of block 4" if h == 5 else None)
    pay = spend([(show(txid(cb[1])), 0)], [out(CHIDI_PUB, 3_000_000_000), out(POOL_PUB, 1_999_990_000)], POOL, POOL_PUB)
    cb[6] = coinbase(6, PARAMS["subsidy"] + 10_000)
    c.add("m6", "m5", [cb[6], pay], T0 + 3600, "block 6, which spends the reward of block 1 and keeps the fee")
    deposit_a = spend([(show(txid(pay)), 0)], [out(DESK, 1_000_000_000), out(CHIDI_PUB, 1_999_995_000)], CHIDI, CHIDI_PUB)
    cb[7] = coinbase(7, PARAMS["subsidy"] + 5_000)
    c.add("m7", "m6", [cb[7], deposit_a], T0 + 4200)
    for h in (8, 9, 10):                                     # block 10 is the first one with half the reward
        cb[h] = coinbase(h)
        c.add(f"m{h}", f"m{h - 1}", [cb[h]], T0 + 600 * h, {9: "block 9, the last one with the full reward", 10: "block 10, the first one with half the reward"}.get(h))
    deposit_b = spend([(show(txid(deposit_a)), 1)], [out(DESK, 500_000_000), out(CHIDI_PUB, 1_499_990_000)], CHIDI, CHIDI_PUB)
    cb[11] = coinbase(11, (PARAMS["subsidy"] >> 1) + 5_000)
    c.add("m11", "m10", [cb[11], deposit_b], T0 + 6600)
    cb[12] = coinbase(12)
    c.add("m12", "m11", [cb[12]], T0 + 7200)
    return c, cb, pay, deposit_a, deposit_b


def bad_blocks(c, cb, pay, deposit_a, deposit_b, now):
    """Blocks that a careful node refuses. Each one is mined, so that only the planted mistake is wrong."""
    m = lambda h: show(txid(cb[h]))  # noqa: E731
    c.add("x-pow", "m12", [coinbase(13)], T0 + 7800, "a block whose hash was never brought under its target", bad_pow=True)
    c.add("x-child", "x-pow", [coinbase(14)], T0 + 8400, "a well-made block that builds on a block without work")
    c.add("x-bits", "m12", [coinbase(13)], T0 + 7800, "a block that chose an easier target than the network allows", bits=0x2000FFFF)
    c.blocks.append(mine("ab" * 32, [coinbase(5)], T0 + 3000)[0])
    c.labels[show(sha256d(bytes.fromhex(c.blocks[-1]["header"])))] = "a block whose parent is in nobody's list"
    median = sorted(T0 + 600 * h if h != 5 else T0 + 2100 for h in range(2, 13))[5]
    c.add("x-time", "m12", [coinbase(13)], median, "a block whose time is exactly the middle of the last 11")
    c.add("x-new", "m12", [coinbase(13)], now + 7201, "a block from one second too far in the future")
    fake = spend([(show(txid(deposit_b)), 1)], [out(DESK, 900_000_000_000)], CHIDI, CHIDI_PUB)
    real = spend([(show(txid(deposit_b)), 1)], [out(DESK, 9_000_000)], CHIDI, CHIDI_PUB)
    c.add("x-merkle", "m12", [coinbase(13), fake], T0 + 7800, "a block whose transactions were changed after it was mined",
          merkle_txs=[coinbase(13), real])
    c.add("x-reward", "m9", [coinbase(10, PARAMS["subsidy"])], T0 + 6000, "a block 10 that keeps the reward of the old era")
    again = spend([(show(txid(pay)), 0)], [out(CHIDI2_PUB, 2_999_990_000)], CHIDI, CHIDI_PUB)
    c.add("x-double", "m8", [coinbase(9, (PARAMS["subsidy"]) + 10_000), again], T0 + 5400, "a block that spends Chidi's coin from block 6 a second time")
    one = spend([(show(txid(deposit_b)), 1)], [out(CHIDI2_PUB, 1_000_000_000)], CHIDI, CHIDI_PUB)
    two = spend([(show(txid(deposit_b)), 1)], [out(DESK, 1_000_000_000)], CHIDI, CHIDI_PUB)
    c.add("x-twice", "m12", [coinbase(13), one, two], T0 + 7800, "a block with two transactions that spend one coin")
    ghost = spend([("cd" * 32, 0)], [out(DESK, 70_000_000)], CHIDI, CHIDI_PUB)
    c.add("x-ghost", "m12", [coinbase(13), ghost], T0 + 7800, "a block that spends a coin that never existed")
    young = spend([(m(10), 0)], [out(CHIDI2_PUB, 2_000_000_000)], POOL, POOL_PUB)
    c.add("x-young", "m12", [coinbase(13), young], T0 + 7800, "a block that spends the reward of block 10 at height 13")
    theft = spend([(show(txid(deposit_b)), 1)], [out(STRANGER_PUB, 1_499_990_000)], STRANGER, STRANGER_PUB)
    c.add("x-owner", "m12", [coinbase(13), theft], T0 + 7800, "a block in which a stranger spends Chidi's coin with his own key")
    forged = spend([(show(txid(deposit_b)), 1)], [out(STRANGER_PUB, 1_499_990_000)], CHIDI, CHIDI_PUB, sign_other=True)
    c.add("x-sig", "m12", [coinbase(13), forged], T0 + 7800, "a block with Chidi's key and a signature for another transaction")
    greedy = spend([(show(txid(deposit_b)), 1)], [out(DESK, 1_500_000_000)], CHIDI, CHIDI_PUB)
    c.add("x-over", "m12", [coinbase(13), greedy], T0 + 7800, "a block with a transaction that pays out 10,000 more than it has")
    zero = spend([(show(txid(deposit_b)), 1)], [out(DESK, 0), out(CHIDI_PUB, 1_499_990_000)], CHIDI, CHIDI_PUB)
    c.add("x-zero", "m12", [coinbase(13), zero], T0 + 7800, "a block with an output of zero")
    c.add("x-cut", "m12", [coinbase(13)], T0 + 7800, "a block whose header lost its last byte", cut=True)


def build(kind):
    c, cb, pay, deposit_a, deposit_b = main_chain()
    now = T0 + 7800
    if kind == "main":
        bad_blocks(c, cb, pay, deposit_a, deposit_b, now)
    elif kind == "reorg":
        # Chidi rents machines and builds two heavy blocks after block 10, in which deposit B goes back to himself.
        back = spend([(show(txid(deposit_a)), 1)], [out(CHIDI2_PUB, 1_999_990_000)], CHIDI, CHIDI_PUB)
        c.add("r11", "m10", [coinbase(11, (PARAMS["subsidy"] >> 1) + 5_000), back], T0 + 6700, "the first of two heavy blocks, in which Chidi sends the coin of deposit B back to himself", bits=HEAVY)
        c.add("r12", "r11", [coinbase(12)], T0 + 7300, "the second heavy block", bits=HEAVY)
        # Somebody else makes four easy blocks after block 9: more blocks, less work.
        for i, h in enumerate((10, 11, 12, 13)):
            c.add(f"l{h}", "m9" if i == 0 else f"l{h - 1}", [coinbase(h, to=STRANGER_PUB)], T0 + 6000 + 300 * i,
                  "the last of four easy blocks after block 9" if h == 13 else None)
        now = T0 + 9000
    elif kind == "tie":
        c.add("a13", "m12", [coinbase(13)], T0 + 7800, "the first of two equal blocks 13")
        late = spend([(show(txid(deposit_b)), 1)], [out(DESK, 300_000_000), out(CHIDI_PUB, 1_199_980_000)], CHIDI, CHIDI_PUB)
        c.add("b13", "m12", [coinbase(13, (PARAMS["subsidy"] >> 1) + 10_000), late], T0 + 7810, "the second of two equal blocks 13, with a third deposit")
        now = T0 + 8000
    return {"params": PARAMS, "blocks": c.blocks}, c.labels, now


def answer(chain, now, confirmations):
    r = check_chain(chain, now)
    return r, deposits(chain, r, DESK, confirmations)


def case(name, chain_name, chains, labels, now, confirmations, story):
    r, found = answer(chains[chain_name], now, confirmations)
    names = []
    for b in chains[chain_name]["blocks"]:
        try:
            names.append(show(sha256d(bytes.fromhex(b["header"]))) if len(b["header"]) == 160 else None)
        except ValueError:
            names.append(None)
    names = [n if n else f"#{i}" for i, n in enumerate(names)]
    return {
        "name": name, "chain": chain_name, "now": now, "confirmations": confirmations, "story": story,
        "blocks": {n: {"label": labels.get(n, ""), "seal": seal(name, n, r["rejected"].get(n, "valid"))} for n in names},
        "tip": seal(name, "tip", r["tip"]), "height": seal(name, "height", r["height"]),
        "deposit_count": len(found),
        "deposits": [seal(name, d["txid"], d["index"], d["value"], d["confirmations"], d["decision"]) for d in found],
    }, r, found


if __name__ == "__main__":
    chains, all_labels = {}, {}
    for kind in ("main", "reorg", "tie"):
        chains[kind], all_labels[kind], _ = build(kind)
    _, _, now_main = build("main")
    cases = []
    for args in (("main", "main", now_main, 6, "One chain and every kind of bad block"),
                 ("one-confirmation", "main", now_main, 1, "The same file, for a desk that credits after one block"),
                 ("two-hours-later", "main", now_main + 7200, 6, "The same file, two hours later"),
                 ("reorg", "reorg", T0 + 9000, 6, "Two rival branches: one is longer, one has more work"),
                 ("tie", "tie", T0 + 8000, 2, "Two blocks of equal work at the same height")):
        c, r, found = case(*args[:2], chains, all_labels[args[1]], *args[2:])
        cases.append(c)
        print(args[0], r["tip"][:12], r["height"], r["rejected"], [(d["value"], d["confirmations"], d["decision"]) for d in found], file=sys.stderr)
    data = {"about": "Invented test data for module bc02. The keys come from public sentences and protect nothing.",
            "desk_address": DESK, "chains": chains, "cases": cases}
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
        f.write("\n")
