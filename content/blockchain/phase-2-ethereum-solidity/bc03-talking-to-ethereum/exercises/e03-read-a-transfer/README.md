# E03. Read a transfer

**Scenario.** Ama's node gives her raw logs. A USDC payment looks like this:

```text
{"address": "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48",
 "topics": ["0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef",
            "0x000000000000000000000000ab5801a7d398351b8be11c439e05c5b3259aec9b",
            "0x0000000000000000000000004b0897b0513fdc7c541b6d9d7e929c4e5364d2db"],
 "data": "0x00000000000000000000000000000000000000000000000000000000017d7840"}
```

The first topic says *which event* (exercise 2). The other two are the sender and the receiver, each a 20-byte address padded to 32 bytes. The data is the amount, a 256-bit number. Nothing in it is a name or a decimal point. And to *ask* the contract something, she must write such 32-byte words herself.

**Task.** These are the rules of the **ABI** (*application binary interface*) for the simple types: every value takes exactly 32 bytes, big-endian, with zeros on the left. Write three functions.

1. `word_address(address)` and `word_uint(n)` give the 32-byte word, as 64 small hex characters. Raise a `ValueError` for an address that is not 20 bytes, and for a number below 0 or at or above 2²⁵⁶.
2. `call_data(selector, *words)` joins them: `0x`, the 4-byte selector, then the words. `call_data("0x70a08231", word_address(a))` is the question "what is the balance of `a`?".
3. `read_transfer(log)` returns `(sender, receiver, amount)`, with the addresses as `0x` and 40 small hex characters. Raise a `ValueError` if the first topic is not the topic of `Transfer`, if there are not exactly 3 topics, if a padded address has anything but zeros in its first 12 bytes, or if the data is not exactly one word.

**Hints.** `f"{n:064x}"` writes a number as 64 hex characters. An address word is `"0" * 24 + address[2:].lower()`. The amount is `int(data, 16)`.

**What if** you did not check the 12 zero bytes? A malicious contract can emit a "Transfer" with garbage in them, and your code would cut off the garbage and see the shop's address. Most real tokens never do this, which is exactly why careless code survives until the day it meets one that does. *Input from the chain is input from strangers.*

**What if** a token has 4 topics for Transfer? Some NFT contracts put the amount (a token ID) in a fourth topic instead of the data. Same name, same first topic, other layout. Refusing what you do not understand is safer than guessing.

**This is a piece of the project.** The watcher reads every payment with `read_transfer`, and asks for `decimals()` with `call_data`.
