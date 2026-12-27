# E08. How many confirmations?

**Scenario.** A customer deposits 2 BTC at Musa's exchange and wants to trade at once. A payment in the newest block has **1 confirmation**; after one more block, 2; and so on. Every block on top makes it harder to undo, because an attacker would have to redo all of them, and then overtake the honest chain. But "harder" is not "impossible". How many blocks are enough for 2 BTC? For 200?

Satoshi Nakamoto answered this in section 11 of the Bitcoin paper. If the attacker has a share `q` of all mining power, and the honest miners `p = 1 − q`, then the chance that the attacker ever catches up from `z` blocks behind is:

```text
λ = z × q / p
P = 1 − Σ (k = 0 … z)  (λ^k × e^(−λ) / k!) × (1 − (q/p)^(z − k))
```

The paper gives a table. For `q = 0.1`: 1 block, 0.2045873; 5 blocks, 0.0009137. For `q = 0.3`: 5 blocks, 0.1773523; 10 blocks, 0.0416605.

**Task.** Write three functions.

1. `attacker_success(q, z)` from the formula. If `q >= 0.5`, return `1.0`: with half of all work or more, the attacker catches up always.
2. `blocks_needed(q, risk)`: the smallest `z` with `attacker_success(q, z) < risk`. The paper's own table says: for `risk = 0.001`, `q = 0.1` needs 5, `q = 0.3` needs 24, `q = 0.45` needs 340. Raise a `ValueError` if `q >= 0.5`.
3. `desk_policy(amount, q, max_loss)`: the smallest `z`, at least 1, so that the expected loss `amount × attacker_success(q, z)` is at most `max_loss`. Big deposits wait longer than small ones.

**Hints.** Compute the Poisson part step by step: start with `poisson = math.exp(-lam)` for `k = 0`, then multiply by `lam / k` for each next `k`. It avoids huge factorials. The formula assumes that every block needs the same work, the way Bitcoin's honest chain looks over a few hours.

**What if** the attacker can rent power? On a small network, the machines for one hour of 51 % can cost a few thousand dollars on a rental market. Ethereum Classic lost millions of dollars in this way in August 2020. Exchanges answered by asking for thousands of confirmations there. *The number of confirmations is a price, not a law of nature*, and lesson 6 shows how to set it.

**What if** you used this table for a chain where blocks come every 15 seconds? Ten confirmations would be two and a half minutes of work, not 100 minutes. Count the *work*, or the time, and not the blocks.

**This is a piece of the project.** Your `deposit-policy.md` turns this into a rule for the desk, and the checker applies it.
