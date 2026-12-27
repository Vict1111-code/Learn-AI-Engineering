# Worked examples: one Saturday at Ama's shop

The examples follow Ama's online shop (invented), which takes payment in USDC on Ethereum, through one Saturday. Each one uses one or two lessons. Together they are what your payment watcher does in the project. No example needs the internet: where a node would answer, a small function plays the node.

## Example 1. Is this the right node, and where is it?

**The question.** Ama's developer gets a new provider URL. Before the shop trusts a single answer from it, three questions: which network is it on, what is its newest block, and how far behind is its finalized block?

```python
import json

ANSWERS = {   # what the new node answers; a real program sends these over HTTP
    "eth_chainId": "0x1",
    "eth_blockNumber": "0x192d9b0",
    "eth_getBlockByNumber finalized": {"number": "0x192d970", "hash": "0x77aa"},
}


def ask(method, *params):
    key = " ".join([method, *[p for p in params if isinstance(p, str)]])
    request = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": list(params)})
    return request, ANSWERS[key]


def quantity(text):
    if text != "0x0" and (not text.startswith("0x") or text[2:3] in ("", "0")):
        raise ValueError(f"not a quantity: {text}")
    return int(text, 16)


request, chain = ask("eth_chainId")
print(request)
if quantity(chain) != 1:
    raise SystemExit("not Ethereum mainnet: stop here")
latest = quantity(ask("eth_blockNumber")[1])
final = quantity(ask("eth_getBlockByNumber", "finalized", False)[1]["number"])
print("mainnet, latest", latest, "finalized", final, "gap", latest - final, "blocks")
print("finality looks", "normal" if latest - final < 200 else "STUCK: tell a person")
```

It prints:

```text
{"jsonrpc": "2.0", "id": 1, "method": "eth_chainId", "params": []}
mainnet, latest 26401200 finalized 26401136 gap 64 blocks
finality looks normal
```

**What it shows.** The chain ID comes first, always (lesson 3): a test network answers every other question just as politely. A gap of 64 blocks is normal (lesson 5). If it ever grew past a few hundred, the shop would keep waiting and send an alarm, not switch to `latest`.

## Example 2. What exactly must the customer pay?

**The question.** Order A-2041 costs 37.45 USDC. The shop stores prices as text. How many units is that, and what happens with a price that the token cannot pay?

```python
from decimal import Decimal

DECIMALS = 6     # read once from the USDC contract with eth_call decimals(), and compared with Circle's documentation


def units(text):
    d = Decimal(text)
    u = d * 10**DECIMALS
    if d <= 0 or u != u.to_integral_value():
        raise ValueError(f"{text} USDC cannot be paid in units of 0.000001")
    return int(u)


for price in ("37.45", "4.10", "19.9999999"):
    try:
        print(price, "USDC =", units(price), "units")
    except ValueError as e:
        print(e)
print("with floats, 4.10 USDC would be", int(float("4.10") * 10**6), "units")
```

It prints:

```text
37.45 USDC = 37450000 units
4.10 USDC = 4100000 units
19.9999999 USDC cannot be paid in units of 0.000001
with floats, 4.10 USDC would be 4099999 units
```

**What it shows.** Decimal text in, whole units out, and a price with more than 6 decimals is refused, not rounded (lesson 1). The last line is the float mistake: one unit short, so a customer who pays exactly the price is told they paid too much, or, the other way round, the shop ships for one unit less.

## Example 3. Read the afternoon's transfers in pieces

**The question.** Payments for today's orders can be anywhere in 1,100 blocks. The provider accepts at most 500 blocks per `eth_getLogs`. Read them all, and keep only real USDC Transfers of the right shape.

```python
USDC = "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48"
TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
SHOP = "0x" + "0" * 24 + "5b38da6a701c568545dcfcb03fcb875f56beddc4"
PAYER = "0x" + "0" * 24 + "ab8483f64d9c6d1ecf9b849ae677dd3315835cb2"


def word(n):
    return "0x" + format(n, "064x")


CHAIN_LOGS = [
    {"block": 26_400_150, "address": USDC, "topics": [TRANSFER, PAYER, SHOP], "data": word(37_450_000)},
    {"block": 26_400_599, "address": USDC, "topics": [TRANSFER, PAYER, SHOP], "data": word(10_000_000)},
    {"block": 26_400_600, "address": "0x" + "11" * 20, "topics": [TRANSFER, PAYER, SHOP], "data": word(5_000_000_000)},
    {"block": 26_400_900, "address": USDC, "topics": [TRANSFER, PAYER, SHOP, word(7)], "data": "0x"},
]
asked = []


def get_logs(start, end):
    if end - start + 1 > 500:
        raise RuntimeError("query exceeds the maximum block range of 500")
    asked.append((start, end))
    return [log for log in CHAIN_LOGS if start <= log["block"] <= end and log["topics"][2] == SHOP]


found, start, end = [], 26_400_100, 26_401_200
while start <= end:
    stop = min(start + 499, end)
    found += get_logs(start, stop)
    start = stop + 1
print("queries:", asked)
for log in found:
    if log["address"].lower() != USDC:
        print(log["block"], "ignored: a contract that only calls itself USDC")
    elif len(log["topics"]) != 3 or len(log["data"]) != 66:
        print(log["block"], "ignored: not an ERC-20 transfer (4 topics: an NFT)")
    else:
        print(log["block"], "USDC payment of", int(log["data"], 16), "units")
```

It prints:

```text
queries: [(26400100, 26400599), (26400600, 26401099), (26401100, 26401200)]
26400150 USDC payment of 37450000 units
26400599 USDC payment of 10000000 units
26400600 ignored: a contract that only calls itself USDC
26400900 ignored: not an ERC-20 transfer (4 topics: an NFT)
```

**What it shows.** Three queries, edges included: the payment in block 26,400,599, the last block of the first piece, is found (lessons 3 and 4). The fake token passes the topic filter, because a node filters on topics, and is dropped by the address check. The NFT shares the Transfer topic and is dropped by the shape check.

## Example 4. The node is busy

**The question.** At 3 p.m., the provider answers "429 Too Many Requests" to the first three questions. The shop must neither give up at once nor hammer it.

```python
class BusyNode:
    def __init__(self, refusals):
        self.refusals = refusals

    def call(self):
        if self.refusals:
            self.refusals -= 1
            raise ConnectionRefusedError("HTTP 429")
        return "0x192d9b0"


def patient(node, tries=5, sleep=lambda s: waits.append(s)):
    for attempt in range(tries):
        try:
            return node.call()
        except ConnectionRefusedError:
            if attempt == tries - 1:
                raise
            sleep(0.2 * 2**attempt)


waits = []
print("answer:", patient(BusyNode(3)), "after waiting", waits, "seconds")
waits = []
try:
    patient(BusyNode(9))
except ConnectionRefusedError:
    print("still busy after", len(waits), "waits: say 'I cannot check now', and ship nothing")
```

It prints:

```text
answer: 0x192d9b0 after waiting [0.2, 0.4, 0.8] seconds
still busy after 4 waits: say 'I cannot check now', and ship nothing
```

**What it shows.** Waiting longer each time (*exponential backoff*) lets a busy provider recover. And when it does not, the answer is "I don't know", never "nobody paid" (lesson 3). The `sleep` is passed in, so a test can check the waits without really waiting: your project's tests can do the same.

## Example 5. Decide every order

**The question.** It is 6 p.m. For each order, add up the payments that are final and the ones that are not yet, check every block hash against the node's chain, and decide: ship, wait, underpaid or unpaid, with any refund.

```python
FINAL, LATEST = 26_401_136, 26_401_200
CHAIN = {26_400_150: "0xa1", 26_400_599: "0xa2", 26_401_100: "0xa3", 26_401_190: "0xa4"}
orders = {"A-2041": 37_450_000, "A-2042": 10_000_000, "A-2043": 25_000_000, "A-2044": 12_000_000, "A-2045": 8_000_000}
payments = {   # order -> list of (units, block, hash in the log)
    "A-2041": [(37_450_000, 26_400_150, "0xa1")],
    "A-2042": [(6_000_000, 26_400_599, "0xa2"), (5_500_000, 26_401_100, "0xa3")],
    "A-2043": [(25_000_000, 26_401_190, "0xa4")],
    "A-2044": [(12_000_000, 26_401_100, "0xdead")],
    "A-2045": [(3_000_000, 26_400_150, "0xa1")],
}


def show(units):
    whole, rest = divmod(units, 10**6)
    return f"{whole}.{rest:06d} USDC"


def decide(want, paid):
    sure = sum(u for u, n, h in paid if CHAIN.get(n) == h and n <= FINAL)
    unsure = sum(u for u, n, h in paid if CHAIN.get(n) == h and FINAL < n <= LATEST)
    if sure >= want:
        return f"ship, refund {show(sure - want)}" if sure > want else "ship"
    if sure + unsure >= want:
        return "wait (paid, not final yet)"
    if sure + unsure > 0:
        return f"underpaid, {show(want - sure - unsure)} missing"
    return "unpaid"


for order, want in orders.items():
    print(order, decide(want, payments.get(order, [])))
```

It prints:

```text
A-2041 ship
A-2042 ship, refund 1.500000 USDC
A-2043 wait (paid, not final yet)
A-2044 unpaid
A-2045 underpaid, 5.000000 USDC missing
```

**What it shows.** A-2042 paid in two parts and ends up overpaid, so the refund is part of the answer. A-2043 is paid but not final: two more epochs, about 13 minutes (lesson 5). A-2044's log comes from a block that the chain no longer has, so it counts as nothing. A-2045 paid less than the price: never ship a part payment. This function is the heart of your project; the project adds the node, the pieces, the busy provider and the checks around it.
