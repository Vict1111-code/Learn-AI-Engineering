---
id: c02
title: Merkle trees and light wallets
minutes: 70
---

## Concept

A block may hold 3,000 payments, and the header has room for one fingerprint. How do you put 3,000 fingerprints into one, so that **changing any payment changes the one**, and so that you can still prove one payment without showing the other 2,999?

Ralph Merkle answered this in 1979, long before Bitcoin. Take the payments' fingerprints (their transaction IDs) and put them in a row. Join them in pairs and hash each pair: now you have half as many. Do it again, and again, until one is left. That last one is the **Merkle root**, and it goes into the header.

```text
                 root
              /        \
          H(AB)          H(CD)
         /     \        /     \
        A       B      C       D       ← transaction IDs
```

Change one letter in payment C, and C's ID changes, so H(CD) changes, so the root changes, so the block's hash changes. The header protects every payment in the block.

And here is the gift: to prove that C is in the block, you do not need A, B and D. You need only **D** (C's neighbour) and **H(AB)** (the neighbour one level up). With those two and C, anybody can recompute the root. For 3,000 payments, the proof has about 12 hashes, because 2¹² is 4,096. That is 384 bytes instead of a whole block.

This proof is called a **Merkle proof** (or Merkle branch), and it makes **light wallets** possible: a phone that keeps only the headers can still check that a payment was included.

## Deep dive

**Odd numbers.** When a level has an odd count, Bitcoin pairs the last hash with **itself**. Simple, and it has a famous flaw. Because of the copy, the lists `[A, B, C]` and `[A, B, C, C]` give the **same root**. In 2012, someone noticed that an attacker could send a node a version of a valid block with a duplicated transaction at the end. The duplicate makes it invalid (the same coin spent twice), but it has the same header hash. A node that then remembered "this block hash is invalid" would refuse the real block forever, and fall off the network. The fix (CVE-2012-2459) is that nodes never mark a block hash as bad for problems that a different body with the same header could avoid. Bitcoin Core's source still begins its Merkle code with a warning to anybody who wants to copy the idea. *Lesson: a fingerprint of a list is only as good as the rule for turning the list into bytes.*

**What a light wallet (SPV) knows, and what it does not.** Section 8 of the Bitcoin paper describes *Simplified Payment Verification*. A light wallet downloads all headers (80 bytes for each of almost a million blocks: less than 80 MB) and checks their proof of work and their chain. When somebody pays it, it asks a full node for a Merkle proof. If the proof leads to a header in the heaviest chain, the payment was **included**.

It does **not** know:

- whether the payment's coins were real (it trusts that the miners checked, and that a dishonest block would not get more work on top),
- whether a later block spends the same coins somewhere else (that is impossible in the heaviest chain, if the miners are honest),
- whether a payment that it does *not* hear about exists. A node can hide payments from it, but it cannot invent them.

So SPV's security is: *"an attacker with less than half the work cannot fool me for long."* That is good for a phone and a coffee. It is not enough for an exchange that credits a million dollars. The full node that you write in the project checks everything itself.

**Signatures are part of the fingerprint, or not.** In Bitcoin's original design, the transaction ID covers the signatures. A signature can be changed slightly by anybody, without breaking it, and that changes the ID. This was called **transaction malleability**, and it broke wallets that tracked payments by ID (lesson 4 tells the story of 2014). Since 2017, SegWit (BIP 141) keeps signatures outside the ID, and adds a second Merkle tree of the *full* transactions, signatures included, whose root is committed in the miner's own transaction. In your project, the header's Merkle root covers the full transactions directly, so nobody can swap a signature without changing the block's hash.

## Technical example

Block 100,000 has four transactions. Here is its root, and the proof for the third one:

```python
import hashlib


def d(b):
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


ids = ["8c14f0db3df150123e6f3dbbf30f8b955a8249b62ac1d1ff16284aefa3d06d87",
       "fff2525b8931402dd09222c50775608f75787bd2b87e56995a7bdd30f79702c4",
       "6359f0868171b1d194cbee1af2f16ea598ae8fad666d9b012c8ed2b79a236ec4",
       "e9a66845e05d5abc0ad04ec80f774a7e585c6e8db975962d069a522137b80c1d"]
a, b, c, dd = (bytes.fromhex(t)[::-1] for t in ids)
ab, cd = d(a + b), d(c + dd)
root = d(ab + cd)
print("root: ", root[::-1].hex())

# The proof for c is: dd on its right, ab on the left one level up.
step1 = d(c + dd)
step2 = d(ab + step1)
print("proof:", step2 == root, "with", len(dd) + len(ab), "bytes instead of the whole block")
```

It prints:

```text
root:  f3e94742aca4b5ef85488dc37c06c3282295ffec960994b2c0d5ac2a25a95766
proof: True with 64 bytes instead of the whole block
```

The header of block 100,000 says that the root is `f3e94742…a25a95766`. Our four IDs give exactly that, so they really are the content of that block.

Now the flaw of the copy, with invented IDs:

```python
import hashlib


def d(b):
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def root(ids):
    level = list(ids)
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [d(level[i] + level[i + 1]) for i in range(0, len(level), 2)]
    return level[0].hex()[:16]


A, B, C = (d(bytes([i])) for i in range(3))
print(root([A, B, C]))
print(root([A, B, C, C]))
```

It prints:

```text
e129dfe02f567fc6
e129dfe02f567fc6
```

Two different lists, one root. A node that sees the second list must refuse the block **without** remembering its hash as bad.

In Go, a Merkle level is a loop over pairs:

```go
package main

import (
	"crypto/sha256"
	"encoding/hex"
	"fmt"
)

func d(b []byte) []byte {
	first := sha256.Sum256(b)
	second := sha256.Sum256(first[:])
	return second[:]
}

func root(level [][]byte) []byte {
	for len(level) > 1 {
		if len(level)%2 == 1 {
			level = append(level, level[len(level)-1])
		}
		var next [][]byte
		for i := 0; i < len(level); i += 2 {
			next = append(next, d(append(append([]byte{}, level[i]...), level[i+1]...)))
		}
		level = next
	}
	return level[0]
}

func main() {
	a, b, c := d([]byte{0}), d([]byte{1}), d([]byte{2})
	fmt.Println(hex.EncodeToString(root([][]byte{a, b, c}))[:16])
}
```

It prints:

```text
e129dfe02f567fc6
```

The same first line as in Python: two programs that never met agree on the root.

## Real-life scenario

Amaka sells phones in Onitsha. Her wallet app is a light wallet. A customer shows her the screen of his own wallet: "Sent, 1 confirmation." Her phone asks a full node for a Merkle proof, gets one, checks that it leads to the newest header, and shows "received". She hands over the phone.

*What if* the full node that she asked belongs to the customer? He cannot invent a payment: the proof must lead to a header with real work on it. But he **can** stay silent about a block in which the same coins went elsewhere. That is why a light wallet asks several nodes, and why one confirmation is weak (lesson 5).

*What if* the wallet accepted a proof with a root that is not in any header that it checked? Then the "proof" proves nothing: anybody can build a tree around a fake payment. **A Merkle proof is a path to a root. The root must already be trusted.**

*What if* the app counted the customer's payment as received because it appeared in the waiting room of the network (the *mempool*), with zero confirmations? Many shops do this for small amounts, and it is a business decision, not a cryptographic one. For a phone worth ₦450,000, Amaka should wait for at least one block, and her policy should say so.

## Common mistakes

- Hashing the hex text of the IDs instead of their bytes, or forgetting to reverse the bytes before hashing.
- Pairing an odd last hash with zeros, or not at all, instead of with itself.
- Changing the caller's list while you append the copy.
- Accepting a proof without checking that its root is in a trusted header.
- Believing that SPV checks that the coins were real. It trusts the miners for that.
- Marking a block hash as bad forever because its *body* was bad. Another body may fit the same header.

## Check yourself

1. How many hashes does a Merkle proof need for a block with 1,000 transactions? Why?
2. Draw the tree for five transactions. Which hashes are copies?
3. Why do `[A, B, C]` and `[A, B, C, C]` have the same root, and why did this matter in 2012?
4. A light wallet received a valid Merkle proof. Name one thing that it still cannot know.
5. Why is it useful that the fingerprint in the header also covers the signatures?

## Sources

Composed from the Bitcoin paper (sections 7 and 8), *Mastering Bitcoin* (chapter on the blockchain, Merkle trees and SPV), *Bitcoin and Cryptocurrency Technologies* (Narayanan and others, chapter 3), MIT MAS.S62 lecture 6 *Wallets and SPV*, the comment at the top of `src/consensus/merkle.cpp` in Bitcoin Core about CVE-2012-2459, and BIP 141. The IDs and the root of block 100,000 are those of the real chain.
