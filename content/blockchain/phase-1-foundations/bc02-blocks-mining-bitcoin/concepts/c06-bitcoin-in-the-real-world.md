---
id: c06
title: Bitcoin in the real world
minutes: 75
---

## Concept

So far, the rules. Now the people, the machines and the money around them, because that is where things break.

**Nodes.** A *full node* is a program, such as Bitcoin Core or the Go program btcd, that downloads every block since 2009 and checks every rule itself. Nobody pays for running one, and tens of thousands of people do, because a full node is the only way to know the truth without trusting anybody. A node talks to a few other nodes (its *peers*) and passes on what it hears: new transactions and new blocks spread across the world in a few seconds, like gossip.

**The waiting room.** A new transaction first lands in every node's **mempool**: valid, but not yet in a block. Miners pick from it, and a block has limited room (about 4 million *weight units*, roughly 1 to 2 MB in practice). So they pick the transactions that pay the most **fee per unit of size**, measured in satoshis per virtual byte (sat/vB). When many people want to pay at the same time, fees rise. When the network is quiet, a tiny fee is enough. Sites like mempool.space show this market live.

**Rewards over time.** The subsidy halves every 210,000 blocks: 50, 25, 12.5, 6.25, and 3.125 BTC since April 2024. Around 2140, it reaches zero, and miners will live from fees alone. Whether fees will be enough to keep the work, and so the security, high, is one of the big open questions of Bitcoin.

**Changing the rules.** A rule change that makes the rules *stricter* (old nodes still accept the new blocks) is a **soft fork**, like SegWit in 2017. A change that makes them *looser* (old nodes refuse the new blocks) is a **hard fork**, and it splits the network unless everybody upgrades. Bitcoin's community is very slow to change anything, on purpose: money that changes its rules easily is not trusted.

## Deep dive

**The day 184 billion bitcoins appeared.** On 15 August 2010, block 74,638 contained a transaction with two outputs of about 92.2 billion BTC each. Each amount alone passed the checks. Their sum overflowed the 64-bit number in the code and wrapped around to a small negative value, so "outputs ≤ inputs" looked true. Within about five hours, a fixed version was released: it refused overflowing sums and any amount above 21 million BTC. The fixed nodes built a new branch from before the bad block, and at block 74,691 it had more work than the old one. Every upgraded node switched, and the 184 billion coins never existed again. Two lessons in one story: **check every sum against overflow**, and **the chain with the most valid work wins, even against a long, wrong chain**.

**51 % attacks are real, on small chains.** Ethereum Classic used proof of work like Bitcoin, but with far fewer miners. On 1 August 2020, an attacker rewrote part of its history and double-spent about 807,000 ETC, around 5.6 million dollars at the time, according to the analysis firm Bitquery. On 6 August, a second attack reorganised more than 4,000 blocks, and large exchanges stopped deposits and withdrawals. The attacker did not break any cryptography. He rented enough mining power to have the most work for a while. Sites like crypto51.app estimate what an hour of 51 % would cost for each coin. For Bitcoin, no market has that much power for rent. For small coins, it can be a few thousand dollars. **An exchange's confirmation policy must depend on the coin, not on a habit.**

**Defending a deposit desk.** The defender's tools are simple and boring, and they work:

1. Run **your own full node**, and never trust a single outside service for "this payment is final".
2. Credit by **work and value**: the bigger the deposit, the more confirmations. For small proof-of-work coins, many more.
3. **Watch for reorgs**: if your node ever switches branch deeper than two blocks, stop crediting and alert a person. Normal reorgs are one block deep.
4. Treat "I could not check" as "do not credit", never as "probably fine".
5. Keep a record of what you credited and from which block, so that you can find out quickly what a reorg undid.

**Selfish mining, briefly.** In 2013, Eyal and Sirer showed that a large miner can sometimes earn more than its share by keeping found blocks secret for a while and releasing them strategically. It does not break the rules, and it shows that the security of proof of work assumes that most of the power is not only honest, but also spread over many independent miners. Large pools are a real concern.

## Technical example

Fee rates decide which transactions a miner picks. A miner with room for 1,000 virtual bytes chooses by sat/vB, not by total fee:

```python
waiting = [("rent", 4_000, 400), ("coffee", 900, 150), ("salary", 6_000, 900),
           ("school fees", 3_500, 250), ("airtime", 300, 140)]   # (name, fee in sat, size in vB)

room, chosen = 1_000, []
for name, fee, size in sorted(waiting, key=lambda t: t[1] / t[2], reverse=True):
    if size <= room:
        chosen.append(f"{name} ({fee / size:.1f} sat/vB)")
        room -= size
print(chosen)
print("left in the mempool:", [n for n, _, _ in waiting if not any(c.startswith(n) for c in chosen)])
```

It prints:

```text
['school fees (14.0 sat/vB)', 'rent (10.0 sat/vB)', 'coffee (6.0 sat/vB)', 'airtime (2.1 sat/vB)']
left in the mempool: ['salary']
```

The salary pays the biggest fee, and its rate is not bad either. But at 900 vB it no longer fits in the room that is left, so it waits for the next block. When many people pay at once, a transaction like this can wait for hours, unless its sender raises the fee.

The halving schedule, and why the supply stops near 21 million:

```python
subsidy, total, era = 50 * 100_000_000, 0, 0
while subsidy:
    total += subsidy * 210_000
    if era in (0, 4, 32):
        print(f"era {era:2}: subsidy {subsidy / 1e8:>12.8f} BTC")
    subsidy //= 2
    era += 1
print("eras:", era, " all bitcoins ever:", total / 1e8)
```

It prints:

```text
era  0: subsidy  50.00000000 BTC
era  4: subsidy   3.12500000 BTC
era 32: subsidy   0.00000001 BTC
eras: 33  all bitcoins ever: 20999999.9769
```

Slightly less than 21 million, because the subsidy is a whole number of satoshis and the halving rounds down.

The overflow of 2010, in Python, which has no overflow, so it is simulated with 64 bits:

```python
def add64(a, b):
    s = (a + b) & (2**64 - 1)
    return s - 2**64 if s >= 2**63 else s


big = 9_223_372_036_854_277_039         # each output: about 92.2 billion BTC, in satoshis
outputs = add64(big, big)
print("sum of the two outputs, as the old code saw it:", outputs)
print("outputs <= inputs of 50 BTC?", outputs <= 50 * 100_000_000)
```

It prints:

```text
sum of the two outputs, as the old code saw it: -997538
outputs <= inputs of 50 BTC? True
```

A negative sum is always "no more than" the inputs, so the check passed. The fix was to check every single amount, and every partial sum, against the 21 million limit before trusting the total.

In Go, a node watches for deep reorgs by comparing the old and the new tip's ancestry:

```go
package main

import "fmt"

// depth: how many blocks of the old branch were undone to reach the new tip.
func depth(parent map[string]string, oldTip, newTip string) int {
	onNew := map[string]bool{}
	for b := newTip; b != ""; b = parent[b] {
		onNew[b] = true
	}
	n := 0
	for b := oldTip; b != "" && !onNew[b]; b = parent[b] {
		n++
	}
	return n
}

func main() {
	parent := map[string]string{"g": "", "a1": "g", "a2": "a1", "a3": "a2", "b2": "a1", "b3": "b2", "b4": "b3"}
	if d := depth(parent, "a3", "b4"); d > 1 {
		fmt.Println("reorg of", d, "blocks: stop crediting and call a person")
	}
}
```

It prints:

```text
reorg of 2 blocks: stop crediting and call a person
```

## Real-life scenario

In 2026, Eko Exchange (invented) lists two coins: Bitcoin, and a small proof-of-work coin with a fraction of a percent of Bitcoin's mining power. Its desk credits both after 6 confirmations. One Saturday night, its node reports a reorg of 140 blocks on the small coin. Three large deposits from new accounts were in the undone blocks, and the same coins now sit in other addresses. The customers have already traded and withdrawn.

*What if* the exchange had looked up the price of an hour of 51 % for that coin? A few thousand dollars, against deposits worth more than a hundred thousand. Six confirmations were a door left open. A good policy would have asked for hours or days of confirmations, or limited deposits until the network grew.

*What if* the exchange's node had paged a person at the first reorg deeper than two blocks? Withdrawals would have stopped within minutes, and part of the money would have stayed. **Defending a desk is mostly about noticing quickly.**

*What if* the exchange had relied on a free outside API for "confirmed: yes"? It would have learned about the reorg when the API's owner did, and it would have no way to check. Your own node is the only witness that you control.

## Common mistakes

- Choosing transactions by total fee instead of fee rate.
- Promising "irreversible after 6 confirmations" for every coin.
- Trusting one outside service as the only source of truth about your own deposits.
- Not watching for reorgs, or watching and not acting.
- Thinking that a 51 % attack breaks cryptography. It only needs the most work for a while.
- Forgetting that the fee market changes by the hour: a fee that was fine yesterday may wait a week.

## Check yourself

1. A transaction pays 3,000 satoshis and has 600 vB. Another pays 1,000 and has 140 vB. Which is more attractive to a miner, and why?
2. What happened in block 74,638, and what two lessons does it teach a developer?
3. Why did Ethereum Classic's attacker not need to break any cryptography?
4. Name three things that a deposit desk does to defend itself against reorgs.
5. What is the difference between a soft fork and a hard fork, in one sentence each?

## Sources

Composed from *Mastering Bitcoin* (chapters on the network, mining and fees), *Bitcoin and Cryptocurrency Technologies* (chapters 3 and 5), the Bitcoin Wiki page *Value overflow incident*, The Block's report of 6 August 2020 on the Ethereum Classic attacks (with Bitquery's figure for the first attack), crypto51.app, mempool.space, MIT MAS.S62 lectures 8 and 11, and Eyal and Sirer, *Majority is not Enough: Bitcoin Mining is Vulnerable* (2013). The halving schedule is Bitcoin's own consensus rule.
