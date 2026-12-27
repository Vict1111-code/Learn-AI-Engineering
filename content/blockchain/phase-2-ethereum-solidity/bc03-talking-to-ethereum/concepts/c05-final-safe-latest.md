---
id: c05
title: Latest, safe, finalized
minutes: 70
---

## Concept

On Bitcoin, a payment becomes harder to undo with each block on top, but it never becomes *final*: you choose a number of confirmations (module 2). Ethereum since September 2022 (*the Merge*) works differently. It runs on **proof of stake**, and it has a moment after which a block is **finalized**.

The clock of proof of stake:

- Time is cut into **slots** of 12 seconds. In each slot, one validator, chosen at random from all who staked 32 ETH or more, may **propose** a block. Sometimes the proposer is offline, and the slot stays empty.
- 32 slots make an **epoch**: 6.4 minutes.
- In every epoch, every validator **votes** (*attests*) once for what it sees as the head of the chain, and for the first block of the epoch, the *checkpoint*.
- When validators holding two thirds of all staked Ether vote for a checkpoint, it is **justified**. When the next checkpoint is justified too, the earlier one becomes **finalized**.

So, normally, a block becomes final 2 to 3 epochs after it was made: about 13 to 19 minutes, or 64 to 96 blocks.

A node tells you where these lines are, through three block tags:

| Tag | Means | Can it change? |
| --- | --- | --- |
| `latest` | The newest block this node has | Yes, it can be replaced in the next seconds |
| `safe` | A block the votes already strongly support (in today's clients, the newest justified checkpoint) | Very unlikely, but possible |
| `finalized` | A finalized block | Only if a third of all staked Ether is destroyed |

A shop that sells cheap things can ship on `safe`. A shop that sells phones, an exchange crediting deposits, a bridge: they wait for `finalized`.

## Deep dive

**Why finality is expensive to undo.** A validator who votes for two different checkpoints at the same height has signed two contradicting messages. Anybody can send both signatures to the chain, and the validator's stake is **slashed**: part is burned and it is thrown out. To finalize two different histories, at least a third of all stake must have voted twice. With tens of millions of ETH staked, undoing a final block would destroy many billions of dollars, and everybody would see who did it. That is the guarantee behind `finalized`.

**Why the tip moves.** Blocks at the very top can still be replaced, a *reorg*. The usual cause is lateness: a proposer publishes its block too late, the next proposer has not seen it and builds on the block before, and the votes follow the second one. The late block is dropped, and the transactions inside it go back to waiting (most come back in a later block, but in a different order, and one that was outbid may never come back). These reorgs are usually one block deep and happen on most days. Deeper reorgs on mainnet are rare, but nothing forbids them before finality.

**When finality stops.** If more than a third of the stake cannot vote (a common client has a bug, a big operator is offline), the chain keeps making blocks, but none becomes final. This happened on mainnet twice in May 2023: for about 25 minutes on 11 May and about an hour on 12 May, because some clients struggled to process old votes. During those hours, `latest` kept moving and `finalized` stood still. If the outage lasts long, the protocol slowly drains the stake of the validators who do not vote (*inactivity leak*) until the others hold two thirds again and finality returns.

What should a program do? It should keep working and keep waiting: payments stay "wait", nothing breaks, and an alarm tells a person that `latest − finalized` is much larger than usual (say over 200 blocks). It should *not* fall back to `latest` "because finality is down". That is exactly the moment when the tip is least trustworthy.

**One block hash, many questions.** A log tells you the block number and the block hash it was in. If the node's chain has a *different* hash at that number now, the log came from a replaced block, and the payment it shows did not happen in this history. Always check the hash before you count, even at `finalized`. Your project's practice node has one such stale log.

**`latest` is per node.** Two providers can be one or two blocks apart, and each can be briefly on a different branch. `finalized` is the same for every honest node. This is one more reason to make decisions on `finalized`: it is the one answer that does not depend on which machine answered.

**Rollups have their own words.** On a rollup such as Arbitrum or Base (module 15), "finalized" can mean "finalized on Ethereum", which takes longer, and the rollup's own blocks are confirmed by a single sequencer much sooner. Read what a tag means on each chain before you use it for money.

## Technical example

Where is a block, from a node's three numbers? And how long until it is final, if finality moves one epoch every 6.4 minutes?

```python
def where(number, latest, safe, finalized):
    if number <= finalized:
        return "final"
    if number <= safe:
        return "safe"
    if number <= latest:
        return "latest"
    return "ahead of this node"


def seconds_to_final(number, finalized):
    if number <= finalized:
        return 0
    epochs = -(-(number - finalized) // 32)      # round up, without floats
    return epochs * 384


latest, safe, finalized = 26_401_200, 26_401_168, 26_401_136
for n in (26_401_100, 26_401_150, 26_401_190, 26_401_201):
    print(n, where(n, latest, safe, finalized), f"~{seconds_to_final(n, finalized) // 60} min to final")
print("gap between latest and finalized:", latest - finalized, "blocks")
```

It prints:

```text
26401100 final ~0 min to final
26401150 safe ~6 min to final
26401190 latest ~12 min to final
26401201 ahead of this node ~19 min to final
gap between latest and finalized: 64 blocks
```

A short reorg, and why the hash check matters. The shop saw a payment in block 101 with hash `0xb1`. A minute later, the node's block 101 is `0xc1`:

```python
seen = [("A-7", 101, "0xb1"), ("A-8", 100, "0xa0")]
chain_before = {100: "0xa0", 101: "0xb1"}
chain_after = {100: "0xa0", 101: "0xc1", 102: "0xc2"}

for name, chain in (("before", chain_before), ("after", chain_after)):
    ok = [order for order, n, h in seen if chain.get(n) == h]
    gone = [order for order, n, h in seen if chain.get(n) != h]
    print(name, "counted:", ok, "gone:", gone)
```

It prints:

```text
before counted: ['A-7', 'A-8'] gone: []
after counted: ['A-8'] gone: ['A-7']
```

In Go: the time of a slot, from the fixed start of the beacon chain (1 December 2020, 12:00:23 UTC). Every slot is exactly 12 seconds, so a slot number is also a clock:

```go
package main

import (
	"fmt"
	"time"
)

const genesis = 1606824023 // seconds, the beacon chain's first slot

func main() {
	for _, slot := range []int64{0, 4_700_000, 11_000_000} {
		t := time.Unix(genesis+12*slot, 0).UTC()
		fmt.Printf("slot %d, epoch %d: %s\n", slot, slot/32, t.Format("2006-01-02 15:04:05"))
	}
}
```

It prints:

```text
slot 0, epoch 0: 2020-12-01 12:00:23
slot 4700000, epoch 146875: 2022-09-15 06:40:23
slot 11000000, epoch 343750: 2025-02-06 06:40:23
```

The Merge happened in slot 4,700,013: a few seconds after the second line.

## Real-life scenario

Musa runs a small exchange in Abuja. Customers deposit USDC and trade it a few minutes later. His first version credits a deposit when its log appears at `latest`.

One afternoon, a deposit of 9,000 USDC is credited, and the customer at once withdraws it as Ether to another address. Thirty seconds later, the block with the deposit is replaced. In the new block, the deposit transaction is missing: the customer had sent a second transaction with the same nonce and a higher fee to another address of their own (lesson 2), and the new proposer took that one. The withdrawal, from Musa's hot wallet, is real. The deposit is gone.

*What if* Musa had credited on `finalized`? The customer would have waited about a quarter of an hour, and the trick would have bought them nothing.

*What if* finality had stopped that day, as in May 2023? With `finalized`, deposits would have queued up and customers would have complained. With `latest`, deposits would have kept flowing at the very moment the chain was least sure of itself. A clear message ("deposits are delayed by the network, your money is safe") is the right answer.

*What if* he had kept a list of every deposit he credited, with block number and hash, and checked it every few minutes? He would have caught the vanished deposit before the next one like it. Your exercise 7 builds exactly this list check.

## Common mistakes

- Treating `latest` as "confirmed". It is the newest guess.
- Using Bitcoin habits ("wait 6 blocks") on Ethereum, where the line that matters is `finalized`.
- Checking the block number of a log but not its hash.
- Falling back to `latest` when `finalized` stops moving.
- Assuming `finalized` means the same thing on every chain.
- Comparing `latest` across two providers and calling the difference an error.

## Check yourself

1. How many slots are in an epoch, and how long is that?
2. Why can a finalized block only be undone at enormous cost? Who pays?
3. A log says block 101 with hash `0xb1`. The node's block 101 has hash `0xc1`. What does that mean for the payment?
4. `latest` is 2,000 blocks ahead of `finalized`. What has probably happened, and what should a shop do?
5. Why is `finalized` the same on all honest nodes, and `latest` is not?

## Sources

Composed from the ethereum.org pages *Proof-of-stake*, *Gasper* and *Single slot finality*, the Ethereum consensus specifications (phase 0, fork choice), the JSON-RPC specification of the block tags, the post-mortem reports on the mainnet finality incidents of 11 and 12 May 2023 (Prysm and the Ethereum Foundation), and reporting by The Block. The beacon chain start time is from the mainnet configuration. The block numbers are invented.
