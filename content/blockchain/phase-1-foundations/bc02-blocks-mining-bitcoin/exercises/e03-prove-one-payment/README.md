# E03. Prove one payment

**Scenario.** Amaka sells phones in Onitsha and keeps a small Bitcoin wallet on her own phone. It cannot store the whole chain: that is more than 700 GB. It stores only the headers, 80 bytes each, about 80 MB for all of them. A customer says: "I paid you, it is in block 100,000." How can her phone check this with a few hundred bytes, instead of downloading the whole block? With a **Merkle proof**. Satoshi Nakamoto described this in section 8 of the Bitcoin paper, as *Simplified Payment Verification* (SPV).

**Task.** Write two functions. All hashes are written as people write them.

1. `make_proof(txids, index)` returns the proof for the transaction at `index`: a list of pairs `(sibling, side)`, from the bottom of the tree to the top. `sibling` is the hash next to ours on each level, and `side` is `"left"` or `"right"`: the side **where the sibling stands**. When a level is odd and ours is the last one, the sibling is ours itself, on the right. Raise an `IndexError` for an index outside the list.
2. `check_proof(txid, proof, root)` starts with `txid` and walks up the proof. Return `True` if it ends at `root`.

**Hints.** Build the levels the way you did in exercise 2. On each level, the sibling of position `i` is `i ^ 1` (0 and 1 are siblings, 2 and 3, and so on). Then `i //= 2` gives your position on the next level. If the sibling is on the left, the parent is `sha256d(sibling + mine)`.

**What if** the phone accepts a proof without checking that the root is in a header that it trusts? Then anybody can make up a tree with the fake payment in it, and send its root along. The proof is only as good as the header at the top, and the header only as good as the work on it (exercise 4).

**What if** a proof says only "it is in the block", and the payment was sent again later from the same coin? SPV says *included*, not *still valid*. Lesson 2 says what a light wallet cannot know.

**This is a piece of the project,** and of your deposit policy: what may a desk believe from a proof, and what not.
