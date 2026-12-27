# Project 2: The deposit desk's chain checker

## The real problem

Every exchange, every payment company and every shop that accepts Bitcoin has the same question many times a day: **may we credit this deposit now?** Credit too early, and a reorganisation can take the money back after the customer has withdrawn it. Ethereum Classic's exchanges learned this in August 2020, when attackers rewrote thousands of blocks and double-spent millions of dollars. Credit too late, and customers leave for a competitor.

Big exchanges answer with their own full nodes and long rule books. Small desks often answer with one free website that says "confirmed", and hope. You build the honest middle: a small program that reads a file of blocks, checks every rule itself, finds the chain with the most valid work, and tells the person at the desk, in plain sentences, which deposits to credit, which to wait for, and which not to touch.

## The situation

**Eko Exchange** in Lagos runs a deposit desk for a small test network that works like Bitcoin. (The exchange, the people and the network are invented. The test data was made with keys from public sentences, and they protect nothing.) Tonight its node collected a file of blocks:

- an honest chain of 13 blocks, with two deposits of Chidi's: one in block 7 and one in block 11,
- a pile of blocks that a careful node must refuse, each one with one planted mistake,
- in another file, two rival branches: a longer one, and a heavier one in which Chidi sends the coin of his second deposit back to himself,
- in a third file, two blocks of equal work at the same height.

Mrs. Bello, who runs the desk, does not read hex. She needs one answer per deposit.

## Where to build it

On your own computer, in a new GitHub repository. **Go** is the language of this course from this module on: everything you need is in its standard library (`crypto/sha256`, `crypto/ed25519`, `encoding/binary`, `encoding/json`, `math/big`). Python with the package `cryptography` is accepted by the self-check too, but the course expects Go.

Put `self_check.py` and `test_data.json` into the repository. Then make the samples:

```bash
python self_check.py --samples
```

The folder `samples` gets `main.json`, `reorg.json`, `tie.json`, and a `README.txt` with the commands to try.

## The rules of this network

The file is JSON: `{"params": {...}, "blocks": [{"header": "…160 hex characters…", "txs": [...]}, ...]}`. The blocks come in the order that the node heard them.

**The header** is 80 bytes, exactly like Bitcoin's (exercise 1): version, previous hash, Merkle root, time, bits, nonce, little-endian, and the block hash is double SHA-256, written reversed.

**A transaction** looks like this:

```text
{"inputs": [{"txid": "…", "index": 0, "key": "…64 hex…", "sig": "…128 hex…"}],
 "outputs": [{"to": "…40 hex…", "value": 30000000}]}
```

The first transaction of a block is the miner's: it has `"coinbase": HEIGHT` and no inputs. Its bytes, from which everything is hashed, are text lines, each ending with `\n`:

```text
tx-v1
coinbase 7                       (only in the miner's transaction)
in TXID INDEX                    (one line for each input)
out ADDRESS VALUE                (one line for each output)
```

- `txid` = double SHA-256 of these bytes, written reversed. Inputs point to coins with it. The keys and signatures are **not** part of it (like SegWit).
- `wtxid` = double SHA-256 of these bytes followed by one line `witness KEY SIG\n` for each input. **The header's Merkle root is made from the wtxids**, so nobody can swap a signature without changing the block's hash.
- An address is the first 20 bytes of SHA-256 of the public key, in hex. Every input signs the bytes above (without witness lines) with Ed25519.

**A block is valid** if all of this holds. Your program reports the **first** rule that a block breaks, with exactly this word:

| Word | The rule |
| --- | --- |
| `bad-header` | the header is 80 bytes of hex (a block without a header is named by its place, `#0`, `#1`, …) |
| `bad-bits` | the bits give a target (not negative, not zero), and it is not easier than `params.pow_limit` |
| `bad-pow` | the block hash, read as a number, is at or below its target |
| `unknown-parent` | the parent is a block that the node already accepted. Only the first block of the file may have a parent of 32 zero bytes |
| `bad-parent` | the parent was refused |
| `bad-time` | the time is later than the median of the times of up to 11 blocks before it, on its own branch |
| `too-new` | the time is at most `params.max_future` seconds after `--now`. It may be fine later |
| `bad-merkle` | the block has transactions, and their wtxids give the root in the header |
| `bad-coinbase` | exactly the first transaction is the miner's, its `coinbase` is the block's height, and its outputs are at most the subsidy plus the fees of the block. The subsidy is `params.subsidy` halved once every `params.halving` blocks |
| `bad-value` | every transaction has outputs, and every value is a whole number above 0 |
| `missing-input` | every input points to a coin that exists on this branch (and every normal transaction has inputs) |
| `double-spend` | no coin is spent twice on this branch, also not inside one block |
| `immature-coinbase` | a miner's coin is spent only `params.maturity` blocks after its own block, or later |
| `wrong-owner` | the input's key hashes to the coin's address |
| `bad-signature` | the signature fits the transaction's bytes |
| `overspend` | the outputs of a normal transaction are at most its inputs |

Check transactions one after another, and update the coins after each one, so that a later transaction can spend an earlier one's output in the same block (example 3). For each input, ask in the order of the table. The miner's reward is checked last, after all transactions, because it needs their fees. Each branch has its own coins: a coin spent in a side branch is still unspent in the main one.

**The best chain** is the valid branch with the most total work, where a block's work is `2²⁵⁶ ÷ (target + 1)`. Of equals, the one heard first.

## What you build

```text
chaincheck/
  go.mod, main.go, chain.go, main_test.go       (split it as you like)
  README.md            how to use it, what a credit means, what it does not check
  deposit-policy.md    one page for Mrs. Bello
  self_check.py, test_data.json, self_check.txt
```

One command:

```text
chaincheck CHAIN.json ADDRESS --now UNIXTIME --confirmations N [--json]
```

With `--json`, it prints one JSON object:

```text
{"tip": "…", "height": 12, "rejected": {"…hash…": "bad-pow", "#29": "bad-header"},
 "deposits": [{"txid": "…", "index": 0, "value": 1000000000, "confirmations": 6, "decision": "credit"}]}
```

- `deposits` lists **every** output to `ADDRESS` in **any** block of the file, also refused and side blocks, once per `(txid, index)`, sorted by txid and index.
- `confirmations` counts only on the best chain: the block with the payment is 1, the tip's block is 1 if the payment is in it. Elsewhere it is 0.
- `decision` is `credit` (at least N confirmations), `wait` (1 to N − 1), or `not-in-best-chain`.

Without `--json`, it prints sentences for a person: the best chain, every refused block with a reason in plain words, and one line per deposit that says what to do. Name each deposit by the first 16 characters of its txid.

The exit code is 0 when it could check (even if nothing may be credited), and 2 when it could not: wrong arguments, a missing or broken file, zero confirmations. *"I could not check" must never sound like "credit it".*

### Your own tests

At least twelve, in Go (`func TestSomething(t *testing.T)` in a `_test.go` file). One for each rule, and one for the edge of each rule that has an edge: exactly at the target, exactly at the median, exactly `max_future`, the last block with the full subsidy, the first block when a reward may be spent.

### Two pages for people

- **README.md**, with the headings *How to use it*, *What a credit means* and *What it does not check*. Does "credit" mean that the money can never be taken back? What if the file came from a node that hides blocks? What does the program assume about the attacker?
- **deposit-policy.md**, one page for Mrs. Bello: how many confirmations for small, medium and large deposits and why (exercise 8), what she does when the program says *not in the best chain* for a deposit that was already credited, and when she stops the desk and calls somebody.

## Before you submit

```bash
python self_check.py
```

It builds your program, runs it on five situations, checks every block, the tip and every deposit, tries wrong input, and writes `self_check.txt`. It tells you *what* is wrong, not the answer. When everything passes, commit that file too. Then read your program's sentences aloud to somebody who does not write code, and ask what they would do. Every hesitation is a sentence to rewrite.

## A plan for the work (18 hours)

| Hours | What |
| --- | --- |
| 2 | Repository, `--samples`, read the file and print each block's hash and height |
| 2 | Bits, target, proof of work, the limit |
| 2 | Parents, heights, branches, and the median time |
| 3 | Transaction bytes, txid, wtxid, Merkle root |
| 3 | Coins per branch, the rules of the table, rewards and fees |
| 2 | Work, the best tip, deposits and decisions |
| 2 | Your own tests, wrong input, sentences |
| 2 | README, deposit policy, and the test with a real person |

## Out of scope

A network connection, a real Bitcoin node, scripts, a database, a web page, speed. A checker that is slow and right is worth more than one that is fast and nearly right. In module 3, you read a live network, and in module 13 you run real nodes.
