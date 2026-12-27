# E05. Gas and fees

**Scenario.** Every step that the Ethereum computer takes costs **gas**: a plain transfer of Ether costs exactly 21,000 gas, a USDC transfer about 50,000 to 65,000. Since August 2021 (EIP-1559), the price of gas has two parts. The **base fee** is set by the network for each block and is **burned** (destroyed). The **priority fee**, or tip, goes to the validator who includes your transaction. You say how much you would pay at most (`max_fee`) and how much tip at most (`max_priority`). Efua's shop pays refunds to customers, and her finance team wants to know, before each refund, what it can cost and what it really cost.

**Task.** All amounts are in wei, as whole numbers. Write three functions.

1. `next_base_fee(parent_base, gas_used, gas_target)`, the rule of EIP-1559. If the parent block used exactly its target, the base fee stays. If it used more, the base fee rises by `parent_base × (used − target) // target // 8`, but by at least 1. If it used less, it falls by `parent_base × (target − used) // target // 8`. So one full block (twice the target) raises it by 12.5 %.
2. `price(base, max_fee, max_priority)` returns the price per gas that the sender really pays: the base fee plus the tip, where the tip is `max_priority`, but never so much that the total goes above `max_fee`. Raise a `ValueError` if `max_fee` is below the base fee (the transaction cannot go into this block), or if `max_priority > max_fee`.
3. `bill(base, max_fee, max_priority, gas_used)` returns a dictionary with `paid`, `burned` and `tip`, all in wei, for the whole transaction.

**Hints.** `min` and `max` do most of the work. Use `//` for every division, as the network does.

**What if** your refund script set `max_fee` exactly to today's base fee? Base fees change by up to 12.5 % per block, every 12 seconds. After two busy blocks, your transaction no longer fits, and it waits in the mempool, sometimes for hours, while the customer writes angry messages. Wallets usually offer about twice the current base fee as `max_fee`, because the unused part is not charged.

**What if** someone sends a transaction with a huge tip by mistake? It is paid, and nobody can give it back. Tools that warn above a sane limit save real money every day.

**This is a piece of the project's world.** The watcher only reads, so it pays nothing. But the shop's refunds, in your runbook, need these numbers.
