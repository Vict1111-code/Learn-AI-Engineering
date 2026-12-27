# E02. The Merkle root

**Scenario.** A block can hold thousands of payments, and the header has room for only one 32-byte fingerprint of all of them: the **Merkle root**. Tolu's colleague wants to check a block from 2010, block 100,000, against what the header says. If his tool computes another root, either the block is fake or the tool is wrong. He must know which.

**Task.** Write `merkle_root(txids)`. It takes a list of transaction IDs, written as people write them (hex, reversed), and returns the root, written the same way.

1. Turn every ID into the computer's byte order.
2. If there is only one, it is the root.
3. Otherwise, make pairs: the first and the second, the third and the fourth, and so on. For each pair, the parent is `sha256(sha256(left + right))`. If a level has an **odd** number, the last one is paired **with itself**.
4. Repeat with the parents, until one is left. Write it back in people's order.

Raise a `ValueError` for an empty list. A block always has at least the miner's own transaction.

Block 100,000 has these four transactions, and its header says that the root is `f3e94742aca4b5ef85488dc37c06c3282295ffec960994b2c0d5ac2a25a95766`:

```text
8c14f0db3df150123e6f3dbbf30f8b955a8249b62ac1d1ff16284aefa3d06d87
fff2525b8931402dd09222c50775608f75787bd2b87e56995a7bdd30f79702c4
6359f0868171b1d194cbee1af2f16ea598ae8fad666d9b012c8ed2b79a236ec4
e9a66845e05d5abc0ad04ec80f774a7e585c6e8db975962d069a522137b80c1d
```

**Hints.** Keep a list called `level` of 32-byte values. `level[i] + level[i + 1]` joins two `bytes`. Write a small `sha256d(b)` first.

**What if** an odd last one were paired with nothing, or with zeros? Then your root differs from every Bitcoin node, and your tool calls every real block with an odd number of transactions fake. *And the rule has a dark side too:* because the last one is copied, the lists `[A, B, C]` and `[A, B, C, C]` give the same root. In 2012, this let somebody make a block look invalid to a node that had cached the wrong version (CVE-2012-2459). Lesson 2 tells the story.

**This is a piece of the project.** The chain checker refuses a block whose transactions do not give the root in its header.
