"""Makes test_data.json for the payment watcher. Everything is invented: blocks, hashes, addresses and payments.

    python make_test_data.py ../files/test_data.json
"""
import copy
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "files"))
import self_check  # noqa: E402  (only for its practice node and seal)

USDC = "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48"
FAKE = "0x" + hashlib.sha256(b"bc03 a token that calls itself USDC").hexdigest()[:40]
TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
FIRST, T0 = 26_400_000, 1_798_300_000
LATEST = FIRST + 1200
FINAL, SAFE = LATEST - 64, LATEST - 32
def keccak256(data: bytes) -> bytes:
    """Finished. The hash function of Ethereum. It is not the same as SHA3-256 in hashlib."""
    mask, lanes = (1 << 64) - 1, [0] * 25
    data += b"\x01" + b"\x00" * (-(len(data) + 1) % 136)
    data = data[:-1] + bytes([data[-1] | 0x80])
    for start in range(0, len(data), 136):
        for i in range(17):
            lanes[i] ^= int.from_bytes(data[start + 8 * i:start + 8 * i + 8], "little")
        r = 1
        for _ in range(24):
            c = [lanes[x] ^ lanes[x + 5] ^ lanes[x + 10] ^ lanes[x + 15] ^ lanes[x + 20] for x in range(5)]
            for i in range(25):
                d = c[(i + 1) % 5]
                lanes[i] ^= c[(i - 1) % 5] ^ (d << 1 | d >> 63) & mask
            x, y, moving = 1, 0, lanes[1]
            for t in range(24):
                x, y = y, (2 * x + 3 * y) % 5
                turn = (t + 1) * (t + 2) // 2 % 64
                lanes[x + 5 * y], moving = (moving << turn | moving >> (64 - turn)) & mask, lanes[x + 5 * y]
            for row in range(0, 25, 5):
                old = lanes[row:row + 5]
                for x in range(5):
                    lanes[row + x] = old[x] ^ ~old[(x + 1) % 5] & mask & old[(x + 2) % 5]
            for j in range(7):
                if r & 1:
                    lanes[0] ^= 1 << (2 ** j - 1)
                r = r << 1 ^ (0x171 if r & 0x80 else 0)
    return b"".join(lane.to_bytes(8, "little") for lane in lanes[:4])


def checksum(raw):
    h = keccak256(raw.encode()).hex()
    return "0x" + "".join(c.upper() if c.isalpha() and int(d, 16) >= 8 else c for c, d in zip(raw, h))


def addr(name):
    return checksum(hashlib.sha256(f"bc03 invented address: {name}".encode()).hexdigest()[:40])


def block_hash(n, fork=""):
    return "0x" + hashlib.sha256(f"bc03 block {n}{fork}".encode()).hexdigest()


def topic(a):
    return "0x" + "0" * 24 + a[2:].lower()


def log(token, sender, to, units, n, index, stale=False):
    return {"address": token, "topics": [TRANSFER, topic(sender), topic(to)], "data": "0x" + f"{units:064x}",
            "blockNumber": hex(n), "blockHash": block_hash(n, "-lost" if stale else ""),
            "transactionHash": "0x" + hashlib.sha256(f"bc03 tx {n} {index}".encode()).hexdigest(), "logIndex": hex(index), "removed": False}


def build():
    orders, logs = [], []
    customer = addr("a customer")

    def order(oid, amount, story):
        o = {"order": oid, "address": addr(oid), "amount": amount, "created_block": FIRST + 100, "story": story}
        orders.append(o)
        return o["address"]

    a = order("A-1001", "25", "one payment of 25 USDC, long final: ship")
    logs.append(log(USDC, customer, a, 25_000_000, FIRST + 300, 1))
    a = order("A-1002", "40", "40 USDC in two payments, the second one 500 blocks after the order")
    logs.append(log(USDC, customer, a, 15_000_000, FIRST + 150, 2))
    logs.append(log(USDC, customer, a, 25_000_000, FIRST + 600, 3))
    a = order("A-1003", "12.5", "12.5 USDC in a block of the last few minutes")
    logs.append(log(USDC, customer, a, 12_500_000, LATEST - 10, 4))
    a = order("A-1004", "30", "20 USDC for an order of 30")
    logs.append(log(USDC, customer, a, 20_000_000, FIRST + 400, 5))
    a = order("A-1005", "18", "18 'USDC' from a token contract that only calls itself USDC, and an old payment from before the order")
    logs.append(log(FAKE, customer, a, 18_000_000, FIRST + 500, 6))
    logs.append(log(USDC, customer, a, 18_000_000, FIRST + 40, 7))
    a = order("A-1006", "10", "10.75 USDC for an order of 10")
    logs.append(log(USDC, customer, a, 10_750_000, FIRST + 900, 8))
    a = order("A-1007", "50", "50 USDC in a block that the node's own chain no longer has")
    logs.append(log(USDC, customer, a, 50_000_000, FIRST + 1000, 9, stale=True))
    a = order("A-1008", "5", "5 USDC exactly in the last final block")
    logs.append(log(USDC, customer, a, 5_000_000, FINAL, 10))
    a = order("A-1009", "7.25", "7.25 USDC, one block after the last final one")
    logs.append(log(USDC, customer, a, 7_250_000, FINAL + 1, 11))
    logs.sort(key=lambda x: int(x["blockNumber"], 16))
    main = {"chain_id": 1, "first": FIRST, "t0": T0, "tags": {"earliest": 0, "latest": LATEST, "safe": SAFE, "finalized": FINAL, "pending": LATEST},
            "hashes": {}, "decimals": {USDC: 6, FAKE: 18}, "logs": logs}
    busy = {**copy.deepcopy(main), "busy": 3}
    later = copy.deepcopy(main)
    later["tags"].update(latest=LATEST + 100, safe=LATEST + 68, finalized=LATEST + 36, pending=LATEST + 100)
    testnet = {**copy.deepcopy(main), "chain_id": 11155111}
    states = {"main": main, "busy": busy, "later": later, "testnet": testnet}
    cases = [
        {"name": "main", "state": "main", "story": "Nine orders, and every kind of payment"},
        {"name": "busy", "state": "busy", "story": "The same, from a busy node that first answers 'too many requests'", "busy": True},
        {"name": "later", "state": "later", "story": "The same chain, 20 minutes later"},
        {"name": "testnet", "state": "testnet", "story": "A node of the Sepolia test network", "refuse": "it refuses a node that is not on Ethereum mainnet"},
    ]
    return orders, states, cases


def answers(orders, states, cases):
    plain = [{k: v for k, v in o.items() if k != "story"} for o in orders]
    path = os.path.join(HERE, "orders.tmp.json")
    with open(path, "w") as f:
        json.dump(plain, f)
    try:
        for c in cases:
            if c.get("refuse"):
                continue
            server, node, url = self_check.serve(states[c["state"]])
            r = subprocess.run([sys.executable, os.path.join(HERE, "paywatch.py"), url, path, "--json"], capture_output=True, text=True)
            server.shutdown()
            got = json.loads(r.stdout)
            c["finalized"] = self_check.seal(c["name"], "finalized", got["finalized"])
            c["status"] = {x["order"]: self_check.seal(c["name"], x["order"], x["status"]) for x in got["orders"]}
            c["amounts"] = {x["order"]: self_check.seal(c["name"], x["order"], x["finalized"], x["pending"], x["refund"]) for x in got["orders"]}
            print(c["name"], [(x["order"], x["status"], x["finalized"], x["pending"], x["refund"]) for x in got["orders"]], file=sys.stderr)
    finally:
        os.remove(path)


if __name__ == "__main__":
    orders, states, cases = build()
    data = {"about": "Invented test data for module bc03: blocks, hashes, addresses and payments are made up.", "orders": orders, "states": states, "cases": cases}
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
        f.write("\n")
    self_check.DATA = data
    answers(orders, states, cases)
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
        f.write("\n")
