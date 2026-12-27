---
id: c03
title: Proof of work and difficulty
minutes: 80
---

## Concept

Who may write the next page of the notebook? If anybody may, a liar writes a thousand pages a second. If one person may, that person can cheat. Bitcoin's answer is strange and clever: **whoever first solves a puzzle that costs real electricity**. The puzzle cannot be solved by being smart, only by trying, so the right to write goes to whoever spends the most, in proportion to what they spend.

The puzzle is this. Hash the 80-byte header. Read the 32 bytes of the hash as one huge number. **It must be at or below a target.** The hash is wild (module 1), so the only way to get a small one is to change something and try again. The miner changes the **nonce**, a 4-byte counter in the header, and hashes, and changes it again, millions of millions of times.

A smaller target means fewer good hashes, so more tries. If the target allows 1 hash in 4,096, a miner needs 4,096 tries on average. In 2026, Bitcoin's target allows roughly 1 hash in several times 10²³, and the miners of the world together try around 10²¹ times per second. So, on average, somebody finds a block about every ten minutes.

And checking? **One** hash. Anybody, on any old laptop, can check in a millionth of a second what cost the miners billions of tries. *Expensive to make, free to check*: that is proof of work.

The **difficulty** changes. Every 2016 blocks (about two weeks), every node looks at how long those blocks really took. Faster than two weeks? The target becomes smaller (harder). Slower? Larger (easier). Nobody decides this; every node computes the same new target from the same blocks.

## Deep dive

**Bits: the target in 4 bytes.** The target is a 256-bit number, but the header stores it in 4 bytes called `bits`, a kind of scientific notation: one byte says how many bytes the number has, three bytes say its first digits. `0x1d00ffff` means "the number `0x00ffff`, followed by `0x1d − 3 = 26` zero bytes". This short form loses precision on purpose, and the rule is that the **short form is the truth**: the target is whatever the bits say. Exercise 4 makes you convert both ways, including the odd rule about a "negative" high bit that Bitcoin inherited from a C library in 2009.

**Work, not blocks.** The *work* of a block is how many hashes it needed on average: `2²⁵⁶ / (target + 1)`. A block with a target four times smaller has four times the work. When two branches compete, nodes add up the work of each branch, not the number of blocks (lesson 5). For the genesis block, the work is `0x100010001`, about 4.3 billion hashes. Today one block is worth roughly 10²³.

**The two-week rule, exactly.** New target = old target × (seconds that the last 2016 blocks took) ÷ 1,209,600. The seconds are first kept between a quarter and four times of two weeks, so one step can never change difficulty by more than a factor of four. And the target may never be easier than the starting value `0x1d00ffff`. One famous detail: Satoshi's code measures the time over **2015** intervals, not 2016, an off-by-one that cannot be fixed without every node changing at once. Such a change is called a *fork*, and lesson 6 explains why the community avoids them.

**Why not just "one block every ten minutes, by clock"?** Because there is no clock that everybody trusts. Each block carries a time that its miner wrote, and miners can lie a little. The rules on time in lesson 5 limit how much. The difficulty rule needs no trusted clock at all: it only needs the times in the blocks, which the work protects.

**What proof of work costs.** Real machines, real electricity, real heat. This is the point and the price. It makes rewriting history cost as much as writing it, and it consumes a lot of energy, which is a serious, open debate. Lesson 6 and module 13 look at other ways to agree, such as proof of stake, and what they give up.

## Technical example

Mining with a very easy target, by hand. Each extra zero bit at the front doubles the average number of tries:

```python
import hashlib
import struct

prefix = b"invented practice block".ljust(76, b".")


def tries_until(bits_of_zeros):
    target = 2 ** (256 - bits_of_zeros) - 1
    nonce = 0
    while True:
        h = hashlib.sha256(hashlib.sha256(prefix + struct.pack("<I", nonce)).digest()).digest()
        if int.from_bytes(h, "little") <= target:
            return nonce + 1, h[::-1].hex()[:16]
        nonce += 1


for zeros in (4, 8, 12, 16):
    tries, start = tries_until(zeros)
    print(f"{zeros:2} zero bits: {tries:6} tries, about {2 ** zeros:6} expected, hash starts {start}")
```

It prints:

```text
 4 zero bits:     17 tries, about     16 expected, hash starts 0ff216406d452f17
 8 zero bits:    922 tries, about    256 expected, hash starts 00b6dc963d4e6948
12 zero bits:   7715 tries, about   4096 expected, hash starts 000b633a16cbb9f8
16 zero bits:  12308 tries, about  65536 expected, hash starts 000035a4a00869f4
```

Look at the last line: 16 zero bits took *fewer* tries than 12. One block is pure luck, like one throw of a die. Over many blocks, every extra zero bit doubles the average, and the average is what the network feels. Bitcoin's genesis block needed 32 zero bits, about 4.3 billion tries on average.

Now the targets and the two-week rule, with the real numbers of block 100,000:

```python
def target(bits):
    return (bits & 0xFFFFFF) << 8 * ((bits >> 24) - 3)


genesis, b100k = target(0x1D00FFFF), target(0x1B04864C)
print(f"genesis target:  {genesis:064x}")
print(f"block 100,000:   {b100k:064x}")
print("work of genesis:", hex(2**256 // (genesis + 1)))
print("block 100,000 needed", round((2**256 // (b100k + 1)) / (2**256 // (genesis + 1))), "times the work of genesis")

two_weeks = 2016 * 600
for took in (7 * 86400, 14 * 86400, 100 * 86400):
    clamped = min(max(took, two_weeks // 4), two_weeks * 4)
    print(f"took {took // 86400:3} days -> target times {clamped / two_weeks}")
```

It prints:

```text
genesis target:  00000000ffff0000000000000000000000000000000000000000000000000000
block 100,000:   000000000004864c000000000000000000000000000000000000000000000000
work of genesis: 0x100010001
block 100,000 needed 14484 times the work of genesis
took   7 days -> target times 0.5
took  14 days -> target times 1.0
took 100 days -> target times 4.0
```

The last line: 100 days would mean a target 7 times easier, but the rule allows at most 4.

In Go, numbers of 256 bits need `math/big`:

```go
package main

import (
	"fmt"
	"math/big"
)

func target(bits uint32) *big.Int {
	t := big.NewInt(int64(bits & 0xffffff))
	return t.Lsh(t, uint(8*((bits>>24)-3)))
}

func main() {
	t := target(0x1d00ffff)
	work := new(big.Int).Lsh(big.NewInt(1), 256)
	work.Div(work, new(big.Int).Add(t, big.NewInt(1)))
	fmt.Printf("%064x\n%#x\n", t, work)
}
```

It prints:

```text
00000000ffff0000000000000000000000000000000000000000000000000000
0x100010001
```

## Real-life scenario

In Nigeria, as in many countries, some people mine at home or rent machines in hosting sites with cheap power. Ifeoma's cousin buys a second-hand miner and asks: "If I run it all night, will I find a Bitcoin block?" Ifeoma computes: the machine does 100 TH/s (10¹⁴ hashes per second), and the network around 10²¹. Her cousin's share is one ten-millionth. With about 52,500 blocks a year, he would find one block every 190 years, on average. That is why small miners join a **pool** and are paid a small, regular share instead of a giant, rare reward.

*What if* he believes a seller who says "this program finds blocks with clever math"? There is no clever math. Anybody who could find good hashes without trying would have broken SHA-256, and would not sell programs on a market. **When someone sells a shortcut through proof of work, they are selling a scam.**

*What if* a small coin with few miners uses the same puzzle as Bitcoin? Then a fraction of Bitcoin's machines, rented for an hour, can out-mine its whole network and rewrite its history. Exactly this happened to several small chains. Lesson 6 looks at one case and at what exchanges learned from it.

*What if* the difficulty did not adjust? When more machines join, blocks would come every minute, then every second, and the network would drown in competing blocks. When half of them leave, blocks would come every twenty minutes. The two-week rule keeps the rhythm without anybody in charge.

## Common mistakes

- Reading the hash as a big-endian number. It is little-endian, the same as reading the *written* (reversed) hash as normal hex.
- Comparing with `<` instead of `<=`: exactly the target is good enough.
- Comparing hashes as text. `"00ff…"` and `"0f00…"` sort differently as text and as numbers when lengths or cases differ.
- Using floating-point numbers for targets or work. They have 53 bits of precision; a target has 256.
- Believing that more blocks means more work. Only the targets tell.
- Checking that a block's hash is below its *own* target, and forgetting to check that the target itself is allowed. A cheater simply writes an easy target into his header. Your project refuses that.

## Check yourself

1. Why is a proof of work expensive to make and cheap to check? Say it in two sentences.
2. Write `0x1b04864c` as a target in words: which number, followed by how many zero bytes?
3. A branch has 3 blocks with target T. Another has 2 blocks with target T/4. Which has more work?
4. The last 2016 blocks took 20 days. Does the target get bigger or smaller, and by how much?
5. What must a node check besides "hash ≤ target" before it trusts a block's proof of work?

## Sources

Composed from the Bitcoin paper (section 4), *Mastering Bitcoin* (chapter on mining and consensus), *Bitcoin and Cryptocurrency Technologies* (chapter 5), MIT MAS.S62 lecture 2 *Proof of Work and Mining*, the Bitcoin developer guide, and the page on bits at Learn Me a Bitcoin. The targets of the genesis block and block 100,000 are those of the real chain. Network figures are rounded orders of magnitude for 2026; check a live explorer such as mempool.space for today's numbers.
