# E04. Bits, target and work

**Scenario.** A block is accepted only if its hash, read as one huge number, is **at or below a target**. The target is a 256-bit number, but the header has room for only 4 bytes, called `bits`. Every two weeks, Bitcoin moves the target so that a block comes about every ten minutes, however many machines mine. Tolu's team wants to show on a screen *how hard* each block was, and to understand why a chain with fewer blocks can still be the heavier one.

**Task.** Write four functions.

1. `target_from_bits(bits)`. The first byte is a size `e`, the other three are a number `m`. The target is `m × 256^(e − 3)`. If `e` is 3 or less, shift right instead: `m >> 8 × (3 − e)`. Bit `0x00800000` is a sign in Bitcoin's old code: if it is set, or if `m` is zero, return `None`.
2. `bits_from_target(target)`, the other way, in the short form that Bitcoin uses: `e` is the number of bytes of the target, and `m` its first three bytes. If the highest bit of `m` would be 1 (it would look negative), move one byte further: `m >>= 8` and `e += 1`.
3. `work(target)`: how many hashes a miner needs on average to find one block: `2**256 // (target + 1)`.
4. `retarget(bits, seconds)`: the two-week rule. 2016 blocks should take `1,209,600` seconds. First keep `seconds` between a quarter and four times of that. The new target is `old × seconds // 1,209,600`, but never above the easiest allowed target, `target_from_bits(0x1d00ffff)`. Return it as bits.

**Hints.** `target.bit_length()` tells you the size: `(target.bit_length() + 7) // 8` bytes. Python has no limit on whole numbers, so 2²⁵⁶ is no problem. Never use floats here.

**What if** you rounded with floats? A float has 53 bits of precision, and a target has 256. Two different targets become one number, and your node disagrees with the others about which chain is heavier. *Consensus code is the one place where "almost the same" means "wrong".*

**What if** the time were not clamped? A miner who controls the times of a few blocks could pretend that two weeks took ten years, and make the next blocks almost free. The clamp, and the rule on timestamps in lesson 5, keep this small.

**This is a piece of the project.** The checker refuses a block whose target is easier than the network allows, adds up the work of every branch, and picks the heaviest.
