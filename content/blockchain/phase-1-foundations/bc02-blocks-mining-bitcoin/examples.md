# Worked examples: one evening at a deposit desk

The examples follow Eko Exchange (invented) through one evening. Each one uses one or two lessons, and together they are what your chain checker does in the project.

## Example 1. Is this header real?

**The question.** A stranger sends the desk an 80-byte header and says: "Here is the newest block." Before anything else, the desk asks three questions: does the hash come out right, is the hash under the block's own target, and is that target one that the network allows?

```python
import hashlib
import struct

LIMIT = 0x00000000FFFF << 208           # the easiest target that Bitcoin allows


def target(bits):
    if bits & 0x00800000:
        return None
    return (bits & 0x7FFFFF) << 8 * ((bits >> 24) - 3)


def judge(raw):
    if len(raw) != 80:
        return "not a header"
    t, bits, nonce = struct.unpack("<III", raw[68:80])
    h = hashlib.sha256(hashlib.sha256(raw).digest()).digest()
    goal = target(bits)
    if goal is None or goal > LIMIT:
        return "its target is easier than the network allows"
    if int.from_bytes(h, "little") > goal:
        return "nobody did the work"
    return "the work is real: " + h[::-1].hex()[:20] + "…"


genesis = (struct.pack("<I", 1) + bytes(32)
           + bytes.fromhex("4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b")[::-1]
           + struct.pack("<III", 1231006505, 0x1D00FFFF, 2083236893))
print(judge(genesis))
print(judge(genesis[:76] + struct.pack("<I", 2083236894)))
print(judge(genesis[:72] + struct.pack("<II", 0x1F00FFFF, 7)))
print(judge(genesis[:79]))
```

It prints:

```text
the work is real: 000000000019d6689c08…
nobody did the work
its target is easier than the network allows
not a header
```

The third header is the cheater's favourite: he writes an easy target into his own header, and his hash really is under it. Without the limit, his "block" would look as good as a real one. **A block's proof of work is only worth the target that the network allows.**

*What if* the header is real, but nobody else has a block that points to it? A real header says that the work was done. It does not say that the block is in the chain that the world follows. That is example 4.

## Example 2. Amaka's phone checks one payment

**The question.** A customer says: "I paid you in block 100,000, the third transaction." Amaka's light wallet has the header (and so the root), and it asks a node for the proof.

```python
import hashlib


def d(b):
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def walk(txid, proof):
    h = bytes.fromhex(txid)[::-1]
    for sibling, side in proof:
        s = bytes.fromhex(sibling)[::-1]
        h = d(s + h) if side == "left" else d(h + s)
    return h[::-1].hex()


ROOT = "f3e94742aca4b5ef85488dc37c06c3282295ffec960994b2c0d5ac2a25a95766"   # from the header
payment = "6359f0868171b1d194cbee1af2f16ea598ae8fad666d9b012c8ed2b79a236ec4"
proof = [("e9a66845e05d5abc0ad04ec80f774a7e585c6e8db975962d069a522137b80c1d", "right"),
         ("ccdafb73d8dcd0173d5d5c3c9a0770d0b3953db889dab99ef05b1907518cb815", "left")]
print("included:", walk(payment, proof) == ROOT)

fake = "6359f0868171b1d194cbee1af2f16ea598ae8fad666d9b012c8ed2b79a236ec5"
print("a changed payment:", walk(fake, proof) == ROOT)
print("the right proof, the wrong side:", walk(payment, [proof[0], (proof[1][0], "right")]) == ROOT)
```

It prints:

```text
included: True
a changed payment: False
the right proof, the wrong side: False
```

Two hashes, 64 bytes, and the phone knows that this payment is in that block. It does **not** know whether the coins were real (the miners checked that), or whether that block will stay in the best chain. For a phone worth ₦450,000, Amaka waits for a few more blocks.

*What if* the node gives her a proof that ends at a root that is not in any of her headers? Then it is a proof of nothing. The walk must end exactly at a root that she already trusts.

## Example 3. One block, three transactions

**The question.** A block spends a coin, and a second transaction in the **same block** spends the change of the first. Is that allowed, and what may the miner claim?

```python
book = {("aa", 0): {"to": "musa", "value": 80_000_000}}
spent = set()
block = [
    ("t1", [("aa", 0, "musa")], [("shop", 50_000_000), ("musa", 29_990_000)]),
    ("t2", [("t1", 1, "musa")], [("ene", 20_000_000), ("musa", 9_980_000)]),
    ("t3", [("aa", 0, "musa")], [("musa2", 79_990_000)]),
]

fees = 0
for txid, inputs, outputs in block:
    problem, total_in = None, 0
    for t, i, owner in inputs:
        if (t, i) in spent:
            problem = "double-spend"
        elif (t, i) not in book:
            problem = "missing-input"
        elif book[(t, i)]["to"] != owner:
            problem = "wrong-owner"
        else:
            total_in += book[(t, i)]["value"]
    if problem:
        print(txid, "refused:", problem, "-> the whole block is refused")
        break
    for t, i, _ in inputs:
        spent.add((t, i))
        del book[(t, i)]
    for k, (to, v) in enumerate(outputs):
        book[(txid, k)] = {"to": to, "value": v}
    fees += total_in - sum(v for _, v in outputs)
    print(txid, "fine, fee", total_in - sum(v for _, v in outputs))
else:
    print("fees the miner may add to the subsidy:", fees)
```

It prints:

```text
t1 fine, fee 10000
t2 fine, fee 10000
t3 refused: double-spend -> the whole block is refused
```

`t2` spends a coin that did not exist before the block: it was made by `t1` a moment earlier. That is fine, because the node updates its book after each transaction. And `t3` tries to spend the coin that `t1` already spent: caught for the same reason. **One bad transaction makes the whole block invalid**, so the fees of `t1` and `t2` count for nothing in this block.

*What if* the node checked all three against the book as it was before the block? `t2` would be refused (its coin "does not exist"), and `t3` accepted. Both answers wrong, in opposite directions.

## Example 4. The reorg at 9 p.m.

**The question.** The desk credited a deposit in block 11, with 2 confirmations. Now two rival branches appear: one with four easy blocks after block 9, one with two heavy blocks after block 10. Which one wins, and what happens to the deposit?

```python
EASY, HEAVY = 0x1F0FFFFF, 0x1F03FFFF


def work(bits):
    return 2**256 // (((bits & 0xFFFFFF) << 8 * ((bits >> 24) - 3)) + 1)


base = [EASY] * 10                                   # blocks 0 to 9, shared by everybody
branches = {
    "ours (10, 11 with the deposit, 12)": base + [EASY, EASY, EASY],
    "light (four easy blocks after 9)": base + [EASY] * 4,
    "heavy (10, then two heavy blocks)": base + [EASY, HEAVY, HEAVY],
}
for name, bits in branches.items():
    print(f"{name:38} blocks {len(bits):2}  work {sum(map(work, bits))}")
best = max(branches, key=lambda n: sum(map(work, branches[n])))
print("best:", best)
```

It prints:

```text
ours (10, 11 with the deposit, 12)     blocks 13  work 53248
light (four easy blocks after 9)       blocks 14  work 57344
heavy (10, then two heavy blocks)      blocks 13  work 77824
best: heavy (10, then two heavy blocks)
```

The light branch is the longest, and it loses. The heavy branch has no more blocks than ours, and it wins, because its two blocks needed about four times the work of ours: it replaced blocks 11 and 12. If block 11 of the heavy branch spends the deposit's coin elsewhere, the deposit is gone, and the checker must now say *not in the best chain*.

*What if* the desk had credited after one confirmation and the customer had already withdrawn? The money is lost. This is exactly the test case `reorg` in your project's self-check.

## Example 5. A policy for the desk

**The question.** How many confirmations for 0.05 BTC, for 2 BTC, for 50 BTC? The desk assumes that an attacker could have at most 10 % of the power, and it accepts an expected loss of at most 0.001 BTC per deposit.

```python
import math


def attacker_success(q, z):
    p, lam = 1 - q, z * q / (1 - q)
    total, poisson = 1.0, math.exp(-lam)
    for k in range(z + 1):
        if k:
            poisson *= lam / k
        total -= poisson * (1 - (q / p) ** (z - k))
    return total


def policy(amount, q=0.1, max_loss=0.001):
    z = 1
    while amount * attacker_success(q, z) > max_loss:
        z += 1
    return z


for amount in (0.05, 2, 50):
    print(f"{amount:>5} BTC: wait for {policy(amount)} confirmations")
print("50 BTC if the attacker could rent 30 %:", policy(50, q=0.3), "confirmations")
```

It prints:

```text
 0.05 BTC: wait for 3 confirmations
    2 BTC: wait for 6 confirmations
   50 BTC: wait for 8 confirmations
50 BTC if the attacker could rent 30 %: 38 confirmations
```

A small deposit is credited after a few blocks, a large one waits for more than an hour, and for a coin whose power can be rented, the numbers explode. Your `deposit-policy.md` writes such a table in words, for the people at the desk.

*What if* the assumption of 10 % is wrong? The table is only as good as the guess about the attacker. That is why the policy also says what to do when the node sees a reorg deeper than two blocks: stop and call a person.
