---
id: c02
title: Transactions, gas and fees
minutes: 75
---

## Concept

A **transaction** is a signed message from one account that asks the world computer to do one thing: send Ether, call a function of a contract, or create a contract. It contains, among other fields:

| Field | What it says |
| --- | --- |
| `chainId` | which network this is for (1 is Ethereum mainnet, 11155111 is the Sepolia test network) |
| `nonce` | the sender's transaction number (lesson 1) |
| `to` | the receiver: a person or a contract (empty to create a contract) |
| `value` | how many wei of Ether go with it |
| `data` | for a contract: which function, with which arguments (lesson 4) |
| `gas` | the most gas this transaction may use (the *gas limit*) |
| `maxFeePerGas`, `maxPriorityFeePerGas` | the most that the sender pays per gas, and the most of that as a tip |

Nobody can change any of it without breaking the signature, and nobody can send it on another network, because the chain ID is signed too (EIP-155).

**Gas** measures work. Every step of the computer has a price in gas: an addition costs 3 gas, writing a new value into storage costs 20,000 gas, and the simplest transfer of Ether costs 21,000 gas in total. The sender pays **gas used × price per gas**, in Ether. If the transaction runs out of gas, it stops, all its changes are undone, and the gas used so far is still paid: the validator did the work.

Since August 2021 (EIP-1559), the price per gas has two parts:

- the **base fee**, set by the protocol for every block, the same for everybody in that block, and **burned**,
- the **priority fee** (tip), chosen by the sender, paid to the validator who includes the transaction.

The sender says: "at most `maxFeePerGas` in total, and at most `maxPriorityFeePerGas` of it as a tip". The base fee is taken first, then the tip, and anything left over is simply not charged.

## Deep dive

**How the base fee moves.** Each block has a gas *target* (half of its limit). If a block uses more than the target, the next base fee rises, up to 12.5 % for a full block. If it uses less, it falls by up to 12.5 %. So the base fee follows demand, block by block, without anybody deciding it. After ten full blocks in a row, it is more than three times higher. This makes fees predictable for the next block and impossible to predict for next week.

**Why burn the base fee?** If validators received it, they would have a reason to fill blocks with their own transactions to push the fee up, or to accept payments outside the protocol. Burning it removes that reason, and it means that Ether's supply shrinks when the network is busy.

**A failed transaction still costs money.** A contract call that runs into an error (*reverts*) undoes all its changes, but it is still in a block, it still used gas, and the sender still pays. Its receipt says `status: 0`. A shop that sees "a transaction from the customer to the token contract" and does not check the status, or does not check the events, may count a payment that failed. Your project reads events, and reverted transactions write no events, which is one reason why events are the safe way to see payments.

**Transaction types.** Ethereum has several formats: type 0 (legacy, one gas price), type 2 (EIP-1559, the usual one today), type 3 (with *blobs* for rollups, since March 2024), and type 4 (since May 2025, which lets a normal account act like a contract for a moment; module 15 comes back to it). A node's answers carry `type`, and good code does not assume that every transaction looks the same.

**Mempool and stuck transactions.** A transaction waits in the mempool until a validator includes it. If its `maxFeePerGas` is below the base fee, it cannot be included, and it waits, sometimes for days. Sending another one with a new nonce does not help: it waits behind the first. The fix is a **replacement**: the same nonce, with at least 10 % more fee (exercise 6).

## Technical example

What a payment costs, and what happens to the money:

```python
GWEI = 10**9

base, max_fee, max_tip = 18 * GWEI, 40 * GWEI, 2 * GWEI
price = base + min(max_tip, max_fee - base)
for name, gas in (("send Ether", 21_000), ("send USDC", 55_000), ("swap on an exchange contract", 150_000)):
    paid = gas * price
    print(f"{name:30} {gas:7} gas  pays {paid / 10**18:.6f} ETH  of which burned {gas * base / 10**18:.6f}")
```

It prints:

```text
send Ether                       21000 gas  pays 0.000420 ETH  of which burned 0.000378
send USDC                        55000 gas  pays 0.001100 ETH  of which burned 0.000990
swap on an exchange contract    150000 gas  pays 0.003000 ETH  of which burned 0.002700
```

(The division by 10¹⁸ is only for the screen.) The same price per gas makes a swap seven times more expensive than a plain transfer: the work is seven times bigger.

How the base fee follows demand, block by block:

```python
def next_base_fee(base, used, target):
    if used == target:
        return base
    if used > target:
        return base + max(base * (used - target) // target // 8, 1)
    return base - base * (target - used) // target // 8


base, target = 10 * 10**9, 18_000_000
history = []
for used in [36_000_000] * 5 + [0] * 5:      # five full blocks, then five empty ones
    base = next_base_fee(base, used, target)
    history.append(round(base / 10**9, 2))
print(history)
```

It prints:

```text
[11.25, 12.66, 14.24, 16.02, 18.02, 15.77, 13.8, 12.07, 10.56, 9.24]
```

Up by an eighth five times, down by an eighth five times, and it does not come back to 10: the steps are percentages, not fixed amounts.

In Go, all of this is whole-number arithmetic with `math/big`, because gas × price can exceed 64 bits for large values:

```go
package main

import (
	"fmt"
	"math/big"
)

func main() {
	gwei := big.NewInt(1_000_000_000)
	base := new(big.Int).Mul(big.NewInt(18), gwei)
	tip := new(big.Int).Mul(big.NewInt(2), gwei)
	price := new(big.Int).Add(base, tip)
	paid := new(big.Int).Mul(price, big.NewInt(55_000))
	burned := new(big.Int).Mul(base, big.NewInt(55_000))
	fmt.Println("paid:", paid, "wei; burned:", burned, "wei")
}
```

It prints:

```text
paid: 1100000000000000 wei; burned: 990000000000000 wei
```

## Real-life scenario

Efua's shop refunds customers in USDC, about 30 refunds on a Friday afternoon. Her script sets `maxFeePerGas` to the base fee that it saw a minute ago, to save money.

*What if* a popular token launch fills blocks at 3 p.m.? The base fee doubles within a few minutes, and all 30 refunds wait. The script, thinking they failed, sends them again with new nonces. In the evening the fee falls, and all 60 are mined: every customer is refunded twice. The right design sets a sensible `maxFeePerGas` (wallets often use twice the current base fee), keeps track of each nonce, and replaces instead of resending.

*What if* a refund transaction reverts because the shop's USDC balance ran out? It is mined, it costs gas, and nothing moves. A script that only checks "the transaction is in a block" tells the customer "refunded". The receipt's `status` and the `Transfer` event say the truth.

*What if* the shop signs a transaction for the test network and somebody broadcasts it on mainnet? With the chain ID in the signature, mainnet nodes refuse it. Before EIP-155 (2016), this kind of *replay* across networks really happened, after Ethereum and Ethereum Classic split.

## Common mistakes

- Setting `maxFeePerGas` too close to the current base fee.
- Resending a "failed" transaction with a new nonce instead of replacing it.
- Believing that a reverted transaction is free, or that "mined" means "succeeded".
- Mixing up the gas limit (the most it may use) and the gas used (what it really used).
- Using floats for wei, gas or fees.
- Assuming that every transaction is type 2.

## Check yourself

1. A transfer uses 21,000 gas at a base fee of 25 gwei and a tip of 1 gwei. How much is paid, and how much is burned?
2. Why does a full block raise the next base fee?
3. A transaction runs out of gas half-way. What is undone, and what is paid?
4. Why does sending a "new" transaction not help when the old one is stuck?
5. What stops a transaction signed for Sepolia from being used on mainnet?

## Sources

Composed from EIP-1559 (*Fee market change for ETH 1.0 chain*), EIP-155 (*Simple replay attack protection*), the ethereum.org pages *Transactions* and *Gas and fees*, *Mastering Ethereum* (chapter on transactions and gas), the Ethereum Yellow Paper's gas schedule, and the documentation of go-ethereum's transaction pool, which sets the 10 % price bump for replacements.
