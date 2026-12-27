# E06. Nonces and stuck payments

**Scenario.** Efua's shop sends refunds from one Ethereum account. Each transaction from an account carries a **nonce**: 0 for the first ever, 1 for the second, and so on. The network runs them strictly in that order, with no gaps and no repeats. This is what stops anybody from sending your signed refund twice. On Friday, the refund with nonce 41 was sent with a fee that was too low. Nonces 42, 43 and 44 went out after it, with good fees, and none of them arrived. Customers are waiting. Efua asks: why, and how do we fix it without paying anybody twice?

**Task.** Write three functions.

1. `next_nonce(confirmed, pending)`. `confirmed` is the number of transactions of the account already in blocks (this is what `eth_getTransactionCount(address, "latest")` gives). `pending` is a set of nonces that are waiting. Return the nonce for a **new** transaction: the first number from `confirmed` on that is not already waiting.
2. `stuck(confirmed, pending)` returns the sorted list of waiting nonces that **cannot** be mined yet, because a smaller nonce is missing. Nonces below `confirmed` are already used: ignore them.
3. `can_replace(old, new)`. A waiting transaction can be replaced by another one with the **same nonce**, if the new one pays clearly more. Nodes ask for at least 10 % more on both the `max_fee` and the `max_priority` (exactly: `new >= old * 110 // 100` for each). `old` and `new` are dictionaries with `nonce`, `max_fee` and `max_priority`. Return `True` or `False`.

**Hints.** For `stuck`, walk up from `confirmed` while the nonce is waiting. Everything waiting above the first gap is stuck. For `next_nonce`, the same walk, and the first nonce that is not waiting is the answer.

**What if** the script sends the refund again with a new nonce, because "the first one failed"? It did not fail. It is waiting. When the fee falls, **both** are mined, and the customer is paid twice. The right fix is a replacement with the same nonce, so that only one of them can ever exist. *A nonce is a promise: this number, once.*

**What if** two servers send refunds from the same account at the same time? Both ask for the next nonce, both get 45, and one of the two transactions is thrown away. One account, one sender: put the nonce in one place.

**This is the runbook part of the project.** Your `runbook.md` says what the shop does with a stuck refund.
