"""paywatch: which orders of the shop have really been paid in USDC, and which ones may be shipped.

    python paywatch.py RPC_URL ORDERS.json [--json]

It asks an Ethereum node over JSON-RPC, and trusts nothing that it cannot check.
"""
import json
import sys
import time
import urllib.error
import urllib.request
from decimal import Decimal, InvalidOperation

MAINNET = 1
USDC = "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48"           # Circle's official address on Ethereum mainnet
TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"   # keccak256("Transfer(address,address,uint256)")
DECIMALS = "0x313ce567"                                       # first 4 bytes of keccak256("decimals()")
MAX_RANGE = 500                                               # many providers refuse larger log queries


class NodeError(Exception):
    pass


class Node:
    def __init__(self, url, sleep=time.sleep):
        self.url, self.sleep, self.next_id = url, sleep, 1

    def call(self, method, *params):
        body = json.dumps({"jsonrpc": "2.0", "id": self.next_id, "method": method, "params": list(params)}).encode()
        self.next_id += 1
        for attempt in range(5):
            request = urllib.request.Request(self.url, body, {"Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(request, timeout=20) as r:
                    answer = json.loads(r.read())
                break
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < 4:          # too many requests: wait longer each time
                    self.sleep(0.2 * 2**attempt)
                    continue
                raise NodeError(f"the node answered HTTP {e.code}") from e
            except (urllib.error.URLError, OSError, ValueError) as e:
                raise NodeError(f"I could not reach the node: {e}") from e
        if "error" in answer:
            raise NodeError(f"the node refused {method}: {answer['error'].get('message')}")
        return answer["result"]


def number(q: str) -> int:
    if not isinstance(q, str) or not q.startswith("0x"):
        raise NodeError(f"not a hex quantity: {q!r}")
    return int(q, 16)


def topic_for(address: str) -> str:
    return "0x" + "0" * 24 + address[2:].lower()


def amount_units(text: str, decimals: int) -> int:
    """'25.5' with 6 decimals -> 25500000. No floats, and no hidden rounding."""
    try:
        d = Decimal(text)
    except InvalidOperation:
        raise ValueError(f"not an amount: {text!r}")
    units = d * 10**decimals
    if d <= 0 or units != units.to_integral_value():
        raise ValueError(f"{text} cannot be paid in units of 10^-{decimals}")
    return int(units)


def show(units: int, decimals: int) -> str:
    whole, rest = divmod(units, 10**decimals)
    return f"{whole}.{rest:0{decimals}d}".rstrip("0").rstrip(".") if rest else str(whole)


def logs_to(node, address, start, end):
    found = []
    while start <= end:
        stop = min(start + MAX_RANGE - 1, end)
        found += node.call("eth_getLogs", {"fromBlock": hex(start), "toBlock": hex(stop), "address": USDC,
                                           "topics": [TRANSFER, None, topic_for(address)]})
        start = stop + 1
    return found


def check(node, orders):
    if number(node.call("eth_chainId")) != MAINNET:
        raise NodeError("this node is not on Ethereum mainnet")
    decimals = number(node.call("eth_call", {"to": USDC, "data": DECIMALS}, "latest"))
    latest = node.call("eth_getBlockByNumber", "latest", False)
    final = node.call("eth_getBlockByNumber", "finalized", False)
    head, finalized = number(latest["number"]), number(final["number"])
    canonical = {}

    def hash_at(n):
        if n not in canonical:
            block = node.call("eth_getBlockByNumber", hex(n), False)
            canonical[n] = block["hash"].lower() if block else None
        return canonical[n]

    report = []
    for o in orders:
        want = amount_units(o["amount"], decimals)
        sure = unsure = 0
        for log in logs_to(node, o["address"], o["created_block"], head):
            if log.get("removed") or log["address"].lower() != USDC or log["topics"][0] != TRANSFER:
                continue
            if log["topics"][2].lower() != topic_for(o["address"]):
                continue
            n = number(log["blockNumber"])
            if hash_at(n) != log["blockHash"].lower():
                continue                                    # the node's own chain does not have this block any more
            value = int(log["data"], 16)
            if n <= finalized:
                sure += value
            else:
                unsure += value
        if sure >= want:
            status = "ship"
        elif sure + unsure >= want:
            status = "wait"
        elif sure + unsure > 0:
            status = "underpaid"
        else:
            status = "unpaid"
        report.append({"order": o["order"], "finalized": str(sure), "pending": str(unsure), "status": status,
                       "refund": str(max(sure - want, 0)) if status == "ship" else "0"})
    return {"latest": head, "finalized": finalized, "decimals": decimals, "orders": report}


WORDS = {"ship": "paid and final: ship it", "wait": "paid, but not final yet: wait about 15 minutes",
         "underpaid": "paid too little: do not ship, ask the customer for the rest", "unpaid": "nothing has arrived"}


def main(argv):
    args = [a for a in argv if a != "--json"]
    if len(args) != 2:
        print("Usage: paywatch RPC_URL ORDERS.json [--json]", file=sys.stderr)
        return 2
    try:
        with open(args[1], encoding="utf-8") as f:
            orders = json.load(f)
        for o in orders:
            if not (isinstance(o.get("address"), str) and len(o["address"]) == 42 and o["address"].startswith("0x")):
                raise ValueError(f"order {o.get('order')}: not an address")
            int(o["address"][2:], 16)
            if type(o.get("created_block")) is not int or o["created_block"] < 0:
                raise ValueError(f"order {o.get('order')}: created_block must be a block number")
        result = check(Node(args[0]), orders)
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"I could not read the orders: {e}. Ship nothing.", file=sys.stderr)
        return 2
    except NodeError as e:
        print(f"I could not check the payments: {e}. Ship nothing.", file=sys.stderr)
        return 2
    if "--json" in argv:
        print(json.dumps(result))
        return 0
    d = result["decimals"]
    print(f"Checked up to block {result['latest']}; final up to block {result['finalized']}.")
    for r in result["orders"]:
        got = show(int(r["finalized"]) + int(r["pending"]), d)
        line = f"Order {r['order']}: {got} USDC, {WORDS[r['status']]}."
        if int(r["refund"]):
            line += f" The customer paid {show(int(r['refund']), d)} USDC too much: refund it."
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
