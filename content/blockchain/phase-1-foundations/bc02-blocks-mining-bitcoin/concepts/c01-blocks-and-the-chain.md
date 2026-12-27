---
id: c01
title: Blocks and the chain of fingerprints
minutes: 70
---

## Concept

Imagine a school notebook in which the class treasurer writes every payment: who paid whom, and how much. A dishonest treasurer could tear out a page, or change a 2 into a 7. Now add one rule: **at the top of every new page, the treasurer must copy the fingerprint (the hash) of the page before it.** Suddenly, changing an old page is not quiet any more. Its fingerprint changes, so the next page's first line is wrong, so *its* fingerprint changes too, and so on, up to today. Anybody who kept a copy of today's fingerprint sees at once that something in the past was touched.

This is a **blockchain**: pages (blocks) full of payments, each one carrying the fingerprint of the one before. In Bitcoin, the fingerprint is SHA-256 applied twice, which you met in module 1.

Every Bitcoin block has two parts:

| Part | What is in it | Size |
| --- | --- | --- |
| **Header** | six small fields, among them the hash of the previous block and one fingerprint of all the payments | always 80 bytes |
| **Body** | the list of transactions | from a few hundred bytes to about 4 MB |

The hash of the block is the hash of its **header only**. The body is protected anyway, because one header field, the *Merkle root*, is a fingerprint of all transactions together (lesson 2). So 80 bytes are enough to stand for everything.

The six fields of the header are: the **version**, the **hash of the previous block**, the **Merkle root**, the **time**, the **bits** (how hard the block had to be, lesson 3) and the **nonce** (the number that the miner changed until the block was hard enough, also lesson 3).

The first block has no parent. Its "previous" field is 32 zero bytes. It is called the **genesis block**, and Satoshi Nakamoto made it on 3 January 2009.

## Deep dive

**Why the chain makes the past expensive.** A hash pointer alone does not stop anybody: a forger who changes block 100 can simply recompute blocks 101, 102, … up to today. With a fast computer, that takes less than a second. What makes it expensive is lesson 3: every block must also pass a very hard test (proof of work). To rewrite block 100, you must redo the work of every block after it, *and* do it faster than the whole honest world, which keeps adding new blocks. The chain turns "I would like to change the past" into "I must outrun everybody". Hash pointers make the change visible; proof of work makes it costly.

**Little-endian, and written backwards.** Bitcoin stores the numbers in the header with the smallest byte first (*little-endian*), as most computers do. The 32-byte hashes are stored in the order the hash function produced them. But people **write** block hashes and transaction IDs with the bytes reversed. Why? In 2009, Satoshi's code printed them as one big little-endian number, and the habit stayed. So the genesis block's hash starts with `6fe28c…` in memory and with `000000…` on every explorer. Both are right. Your code must be clear about which one it holds, at every moment. Exercise 1 trains this, because it is the most common bug in Bitcoin code written by newcomers.

**Height.** The **height** of a block is the number of blocks before it. Genesis has height 0. Height is not stored in the header (since 2012, BIP 34 puts it into the miner's own transaction). A node knows a block's height only by following the parent pointers down to genesis.

**What a block does not tell you.** A block hash tells you that the content did not change. It does not tell you that the payments inside are allowed, that the coins exist, or that the block is part of the chain everybody follows. Those are three more questions, and they are the subject of the rest of this module. A careful node asks all of them, for every block.

**Who decides what goes into a block?** The miner who makes it. Anybody may make a block, but the rest of the network accepts it only if it follows every rule. This is the deep idea: nobody is in charge, but everybody checks.

## Technical example

Here is the header of the genesis block, built field by field, and its hash in both directions:

```python
import hashlib
import struct

version, time, bits, nonce = 1, 1231006505, 0x1D00FFFF, 2083236893
prev = bytes(32)
merkle = bytes.fromhex("4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b")[::-1]

header = struct.pack("<I", version) + prev + merkle + struct.pack("<III", time, bits, nonce)
digest = hashlib.sha256(hashlib.sha256(header).digest()).digest()

print(len(header), "bytes")
print("in memory:   ", digest.hex())
print("as people write it:", digest[::-1].hex())
```

It prints:

```text
80 bytes
in memory:    6fe28c0ab6f1b372c1a6a246ae63f74f931e8365e15a089c68d6190000000000
as people write it: 000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f
```

Now the reason for the chain. Three small blocks, each with the hash of the one before. Change one letter in the first one, and look at the third:

```python
import hashlib


def h(text):
    return hashlib.sha256(hashlib.sha256(text.encode()).digest()).digest()[::-1].hex()


def chain(payments):
    prev, hashes = "0" * 64, []
    for p in payments:
        prev = h(prev + "|" + p)
        hashes.append(prev[:16])
    return hashes


print(chain(["Ada pays Musa 5", "Musa pays Ene 2", "Ene pays Tolu 1"]))
print(chain(["Ada pays Musa 9", "Musa pays Ene 2", "Ene pays Tolu 1"]))
```

It prints:

```text
['c7824996eb742d2f', 'dd2c655e48b3e2f3', '6c5a041ef679f7bf']
['2fbbe82dccc58e49', '53c2e9a144506a32', '82babbcfb6f3f2fc']
```

Only the first payment changed, and **every** fingerprint after it is different. Somebody who wrote down only the last one, `6c5a041ef679f7bf`, on Tuesday sees on Wednesday that the past was touched.

In Go, the same header is built with `encoding/binary`:

```go
package main

import (
	"crypto/sha256"
	"encoding/binary"
	"encoding/hex"
	"fmt"
	"slices"
)

func main() {
	merkle, _ := hex.DecodeString("4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b")
	slices.Reverse(merkle)
	header := binary.LittleEndian.AppendUint32(nil, 1)
	header = append(header, make([]byte, 32)...)
	header = append(header, merkle...)
	for _, v := range []uint32{1231006505, 0x1d00ffff, 2083236893} {
		header = binary.LittleEndian.AppendUint32(header, v)
	}
	first := sha256.Sum256(header)
	second := sha256.Sum256(first[:])
	hash := second[:]
	slices.Reverse(hash)
	fmt.Println(len(header), hex.EncodeToString(hash))
}
```

It prints:

```text
80 000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f
```

## Real-life scenario

Tolu's start-up shows customers the block in which their payment arrived. One morning, support gets three angry messages: *"Your app says my payment is in block 6fe28c0ab6…, and the explorer says there is no such block!"* The developer had printed `digest.hex()` instead of the reversed form. The payments were fine. The trust was not: two customers asked for their money back, and one wrote a public post about a "fake exchange".

*What if* the team had written one test with the genesis block, whose hash every Bitcoin developer knows? It would have failed on the first day. **One known value from the real world is worth a hundred tests that you invented yourself**, because your own tests share your misunderstandings.

*What if* a forger sends Tolu's app a block with a correct-looking hash pointer, but with payments that were never made? The pointer only says "I come after that block". It does not say "my content is allowed". If the app shows any block that points to a known parent, it can be fooled by anybody. The rest of this module builds the other checks.

*What if* the app remembers only the newest block hash, and a storm of new blocks arrives? Lesson 5 explains why the newest block is the least certain one, and why a careful app waits.

## Common mistakes

- Printing a hash in memory order instead of the reversed order that everybody else uses, or the other way round.
- Hashing the whole block instead of the 80-byte header, or hashing the header as text instead of as bytes.
- Packing numbers big-endian (`">I"`) where Bitcoin uses little-endian (`"<I"`).
- Believing that the hash pointers alone protect the past. Without proof of work, anybody recomputes the chain in a second.
- Storing the height as if it were part of the header.
- Treating "the block points to a block I know" as "the block is valid".

## Check yourself

1. Why is it enough to hash 80 bytes, when a block can be 4 MB?
2. Somebody changes one payment in block 500,000 and recomputes every hash after it. Why does the network still not believe him?
3. The genesis block's hash starts with `6fe2` in memory. What do the first characters look like on an explorer, and why?
4. Which header field tells you the height of a block? (Careful.)
5. Name three questions that a node must still ask after it has checked a block's hash pointer.

## Sources

Composed from the Bitcoin paper (Satoshi Nakamoto, 2008, sections 3 and 4), *Mastering Bitcoin* by Antonopoulos and Harding (chapter on the blockchain), the Bitcoin developer guide's chapter *Block Chain*, BIP 34, and the pages on block headers at Learn Me a Bitcoin. The genesis block's values are those of the real Bitcoin chain.
