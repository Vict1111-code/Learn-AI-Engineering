---
id: c05
title: "Agreement: the chain with the most work"
minutes: 80
---

## Concept

Thousands of computers around the world, owned by strangers, none in charge. Blocks arrive late, in different orders, sometimes two at the same moment. How do they all end up with **the same list of payments**?

With one rule that every node applies by itself: **follow the valid chain that has the most work.**

- *Valid*: every block in it follows every rule (the hash under its target, the target allowed, the right parent, a sensible time, the transactions correct). One bad block makes it and everything on top of it invalid, however much work is behind them.
- *The most work*: add up the work of every block from genesis to the tip. The highest sum wins. With honest miners, this is nearly always the longest chain, so people say "longest chain". The real rule is work.

Sometimes two miners find a block at almost the same time. For a few minutes, the world is split: some nodes saw block A first, some saw block B. Both are valid, both have the same work. Each node stays with the one it saw **first**. Then a miner finds the next block on top of A. Now A's branch has more work, and every node that was on B switches to A. This switch is a **reorganisation** (reorg). Block B becomes *stale*: its reward is lost, and its payments go back into the waiting room (the *mempool*) to be mined again, unless A's branch already contains them.

This is why nobody should trust the newest block too much. Each block on top of yours is called a **confirmation**. The block that contains your payment is the first confirmation. With every block on top, undoing your payment needs more work, and an attacker must not only redo that work, but also catch up with the honest miners who keep building.

## Deep dive

**How safe is "six confirmations"?** Satoshi computed it in section 11 of the paper. Let `q` be the attacker's share of all mining power. The attacker's chance to ever catch up from `z` blocks behind falls exponentially with `z`, as long as `q < 0.5`. With `q = 10 %`: 20 % for one block, 0.09 % for five. With `q = 30 %`: 17.7 % for five blocks, and 24 blocks are needed to get below 0.1 %. With `q ≥ 50 %`, no number is enough: the attacker can always catch up. "Six confirmations" is a habit from these tables, not a law. Exercise 8 turns the formula into a desk policy: big amounts wait longer.

**Time has rules too.** Each block carries a time that its miner wrote. Two checks keep it honest enough:

1. **Not too old**: it must be later than the **median** of the times of the 11 blocks before it (*median time past*, BIP 113). The median, not the last one, because a single miner with a wrong clock should not block everybody. So a block's time may be earlier than its parent's, and it is still valid.
2. **Not too far ahead**: a node refuses a block whose time is more than **two hours** ahead of its own clock. But unlike every other rule, this one changes with time: the same block may be fine an hour later. A careful node does not mark such a block as bad forever. It just does not accept it *yet*. Your project calls this `too-new`, and its self-check runs the same file "two hours later".

**Orphans and invalid parents.** A block whose parent the node has never seen is not invalid; the parent may simply be late. Nodes keep such blocks aside for a short time. A block whose parent is *invalid* is always invalid, because a chain is only valid if every block in it is. Your project refuses both, with different names, so that a person can tell "I could not check this" from "this is wrong".

**Ties.** Two tips with the same work: keep the first one seen. This sounds arbitrary, and it is. It works because it is stable: nodes do not jump back and forth, and the next block decides.

**The attacker's real plan.** The classic *double spend* goes like this: pay an exchange, wait for its confirmations, sell the coins for another currency and withdraw. Meanwhile, mine a secret branch from before the payment, in which the same coins go back to yourself. When the secret branch has more work, publish it. Every honest node switches, the payment to the exchange vanishes, and the attacker keeps both the coins and what he bought. The defence is not cleverness, it is economics: make the attacker need so much work that it costs more than he can steal. That is what a good deposit policy does.

## Technical example

The time rule, with the median. The last block in the list is 5 minutes earlier than the one before it, and it is still valid:

```python
import statistics

times = [1000, 1600, 2200, 2800, 3400, 4000, 4600, 5200, 5800, 6400, 7000]   # the last 11 blocks
median = sorted(times)[len(times) // 2]
print("median time past:", median, "and statistics agrees:", statistics.median(times) == median)

for new in (6700, 4000, 4001, 3000):
    print(new, "valid" if new > median else "too old")

now = 7100
for new in (now + 7200, now + 7201):
    print(new, "fine" if new <= now + 7200 else "too new, try again later")
```

It prints:

```text
median time past: 4000 and statistics agrees: True
6700 valid
4000 too old
4001 valid
3000 too old
14300 fine
14301 too new, try again later
```

Two branches, one longer and one heavier. A "longest chain" node and a "most work" node disagree:

```python
def target(bits):
    return (bits & 0xFFFFFF) << 8 * ((bits >> 24) - 3)


def work(bits):
    return 2**256 // (target(bits) + 1)


EASY, HEAVY = 0x1F0FFFFF, 0x1F03FFFF
honest = [EASY] * 3      # three blocks after the fork
secret = [HEAVY] * 2     # two blocks after the fork, each about four times harder
print("blocks:", len(honest), "against", len(secret))
print("work:  ", sum(map(work, honest)), "against", sum(map(work, secret)))
print("the most work is on the", "secret" if sum(map(work, secret)) > sum(map(work, honest)) else "honest", "branch")
```

It prints:

```text
blocks: 3 against 2
work:   12288 against 32768
the most work is on the secret branch
```

And the safety of confirmations, from the paper's formula:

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


for q in (0.1, 0.3):
    print(f"q = {q}:", "  ".join(f"z={z}: {attacker_success(q, z):.4f}" for z in (1, 3, 6, 12)))
```

It prints:

```text
q = 0.1: z=1: 0.2046  z=3: 0.0132  z=6: 0.0002  z=12: 0.0000
q = 0.3: z=1: 0.6277  z=3: 0.3246  z=6: 0.1321  z=12: 0.0236
```

With a tenth of the power, six blocks leave a chance of about 1 in 4,000. With three tenths, six blocks leave more than 1 in 10.

In Go, the median of the last 11 times needs a sorted copy, so the chain's own list is not changed:

```go
package main

import (
	"fmt"
	"slices"
)

func medianTimePast(times []uint32) uint32 {
	if len(times) > 11 {
		times = times[len(times)-11:]
	}
	s := slices.Clone(times)
	slices.Sort(s)
	return s[len(s)/2]
}

func main() {
	chain := []uint32{1000, 1600, 2200, 2800, 3400, 4000, 4600, 5200, 5800, 6400, 7000, 6700}
	fmt.Println(medianTimePast(chain), chain[len(chain)-1])
}
```

It prints:

```text
4600 6700
```

## Real-life scenario

Eko Exchange (invented) credits deposits after one confirmation, because customers complain about waiting. One evening, a customer deposits 2 BTC, sells them for naira at once, and withdraws to his bank. Twenty minutes later, a reorg of two blocks replaces the block with his deposit. In the new branch, the same coins went to another of his addresses. The exchange has lost the money, and the customer's bank transfer has already left.

*What if* the exchange had waited for six confirmations on large deposits? With the paper's numbers, an attacker with 10 % of the power would have needed luck of about 1 in 4,000, and he could not rent that much power on any market for Bitcoin. **The confirmations are the price of the attack, and the exchange chooses the price.**

*What if* the exchange's node counts blocks instead of work? An attacker who mines a few heavy blocks (with a harder target) could make the exchange follow a branch that the rest of the world ignores, or ignore the branch that the world follows. The node would show deposits that do not exist anywhere else. Your project has exactly this branch in its test data.

*What if* a block arrives two hours and one second in the future, and the node marks it as invalid forever? An hour later, the whole network builds on that block, and the exchange's node is stuck on a dead branch, believing in an old world. "Not yet" and "never" are different answers.

## Common mistakes

- Saying "longest chain" and coding "most blocks". Code the work.
- Requiring each block's time to be later than its parent's. The rule is the median of 11.
- Using `>=` against the median: a block exactly at the median is too old.
- Treating "too far in the future" as permanently invalid.
- Switching on a tie, so the node jumps back and forth.
- Counting confirmations in a side branch, or counting the block itself as zero. The block that contains the payment is confirmation 1.
- Believing that confirmations protect against an attacker with half of all work.

## Check yourself

1. Two branches: 5 blocks with target T, and 3 blocks with target T/2. Which does a node follow?
2. The last 11 block times are 10, 20, …, 110 minutes. Is a new block at minute 60 valid? At minute 61?
3. Why is "more than two hours in the future" handled differently from every other rule?
4. Explain the double spend against an exchange in four steps.
5. With 30 % of the power, how many confirmations make an attack less likely than 1 in 1,000?

## Sources

Composed from the Bitcoin paper (sections 4, 5 and 11), *Mastering Bitcoin* (chapter on mining and consensus), *Bitcoin and Cryptocurrency Technologies* (chapters 2 and 5), MIT 15.S12 session 4 (*Blockchain Basics and Consensus*), BIP 113, and the Bitcoin developer guide's sections on forks. The probabilities are computed with the formula of section 11, and they match the paper's tables.
