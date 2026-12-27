# E06. The coin book

**Scenario.** Bitcoin has no accounts and no balances. It has a book of **unspent coins** (UTXOs, *unspent transaction outputs*). A payment destroys some coins and creates new ones. Musa runs a small exchange's back office. A customer sends 0.5 BTC from a coin of 0.8: the payment has one input (the 0.8 coin) and two outputs (0.5 to the shop, and about 0.3 back to himself, as *change*). What is missing between them is the fee for the miner. Musa's book must be right to the last satoshi, every time, and it must never be half right.

**Task.** The book is a dictionary with two keys: `"unspent"` maps `(txid, index)` to a coin `{"to", "value", "height", "coinbase"}`, and `"spent"` is a set of `(txid, index)` that were used already.

Write `apply(book, tx, txid, height, maturity=100)`. `tx` has `"inputs"`, a list of `{"txid", "index", "owner"}`, and `"outputs"`, a list of `{"to", "value"}`. Check everything **before** you change anything. Raise `ValueError` with exactly one of these words, at the first problem, in this order for each input:

| Word | When |
| --- | --- |
| `"no-inputs"` | the list of inputs is empty (only the miner's own transaction has none, and it is not handled here) |
| `"bad-value"` | an output value is not a whole number above 0 |
| `"double-spend"` | an input is in `spent`, **or** it is used twice in this transaction |
| `"missing-input"` | an input is not in `unspent` |
| `"immature-coinbase"` | the coin is a miner's reward, and `height − coin height < maturity` |
| `"wrong-owner"` | `owner` is not the coin's `to` (in a real node, a signature answers this question) |
| `"overspend"` | the outputs together are more than the inputs |

When all is good, move the inputs from `unspent` to `spent`, add the new coins under `(txid, 0)`, `(txid, 1)`, …, with this `height` and `coinbase: False`, and return the fee.

**Hints.** First a loop that only checks and adds up. Then a second loop that changes the book. `type(v) is int` is stricter than `isinstance`, because `True` is an `int` in Python.

**What if** your function changed the book while it checked, and raised an error at the third input? The first two coins are gone, and nothing was paid. In August 2010, a bug of the other kind, an addition that overflowed, created **184 billion bitcoins** in block 74,638 (the *value overflow incident*). Lesson 6 tells it. *Money code checks everything, and then does everything, or nothing.*

**This is a piece of the project.** The chain checker does exactly this for every transaction, with a real signature in the place of `owner`.
