# E07. Most work wins

**Scenario.** Two miners find a block at almost the same moment. Half of the world hears one first, half the other. For a few minutes there are two tips. Then a third block arrives on one of them, and every honest node moves to that branch: this is a **reorganisation** (reorg). The payments of the losing block are not lost, most of them go back into the waiting room (the *mempool*) and are mined again. But a payment that the other branch spent differently is gone. Musa's desk must notice both.

People often say "the longest chain wins". The rule is **the chain with the most work**. With fair miners, these are nearly always the same. Against an attacker who chose a harder target, they are not.

**Task.** `blocks` maps a block's hash to `{"parent": hash or None, "bits": int, "txs": [txid, ...]}`, and the first txid of every block is the miner's reward. `arrival` is the list of hashes in the order this node heard them. Write three functions.

1. `best_tip(blocks, arrival)`: the block whose branch, from the first block to it, has the most total work. Of two equals, the one that arrived **first**. The work of one block is `2**256 // (target + 1)`, and `target_from_bits` is finished for you.
2. `reorg(blocks, old_tip, new_tip)` returns `(undo, redo)`. `undo` is the list of blocks to take off, from `old_tip` down to the last common block (not included). `redo` is the list of blocks to put on, from the block after the common one up to `new_tip`.
3. `back_to_mempool(blocks, undo, redo)`: the txids of the undone blocks that are **not** in the redone blocks, without the miners' rewards, in the order they appeared (oldest block first).

**Hints.** Walk from a block to the first one with `parent`, and keep a dictionary of the total work, so you add each block only once. For `reorg`, make the set of all ancestors of `new_tip`, then walk down from `old_tip` until you meet one.

**What if** the node counted blocks? An attacker mines 2 blocks with a target four times harder, in secret. The honest chain grows by 3 easy blocks. The counting node stays with the 3 easy ones, while every correct node in the world follows the 2 heavy ones. The counting node now believes in payments that the rest of the world does not have. *You are not on the same chain as everybody else, and you do not know it.*

**What if** you forgot `back_to_mempool`? After every small reorg, honest payments disappear from your screen, and customers write angry e-mails about money that is in fact on its way.

**This is a piece of the project.** The checker picks its tip exactly like `best_tip`, and the desk reads the deposits from that branch only.
