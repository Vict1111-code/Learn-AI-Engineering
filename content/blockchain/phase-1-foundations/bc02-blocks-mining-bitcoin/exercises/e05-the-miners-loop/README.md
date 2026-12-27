# E05. The miner's loop

**Scenario.** Mining is not clever. It is a loop: put a number into the header, hash, compare with the target, and try the next number. Bitcoin's miners do this about 10²¹ times every second (about a zettahash), together. Ifeoma wants to see this with her own eyes before she believes it, and she wants to know what a miner does when four billion numbers are not enough.

**Task.** Write two functions.

1. `mine(prefix, target, start=0, budget=1_000_000)`. `prefix` is the first 76 bytes of a header: everything except the nonce. Try the nonces `start`, `start + 1`, …, at most `budget` of them, and never above `2**32 − 1`, because the nonce has only 4 bytes. For each nonce, the header is `prefix + nonce` as 4 bytes little-endian. Return the **first** nonce whose header hash is at or below `target`, or `None`.
2. `hash_number(header)` returns the hash of a header as the number that is compared with the target. The 32 bytes of SHA-256(SHA-256(header)) are read **little-endian**. This is the same thing as reading the written, reversed hash as a normal hex number.

**Hints.** `struct.pack("<I", nonce)` makes the 4 bytes. `int.from_bytes(digest, "little")` reads the hash. `range(start, min(start + budget, 2**32))` respects both limits.

**What if** every nonce fails? With today's difficulty, four billion tries are nothing: a modern machine does them in less than a millisecond. So the miner changes something else in the block, usually a counter inside its own transaction (the *extra nonce*), which changes the Merkle root, and starts again at nonce 0. Sometimes it moves the time by a second.

**What if** someone claims "I found a block" and sends only a header? Checking takes **one** hash. Finding it took billions. This difference is the whole idea of proof of work: *expensive to make, free to check.*

**This is a piece of the project.** Your test data was mined with this loop, with a very easy target. In the checker, you write only the checking half: `hash_number(header) <= target`.
