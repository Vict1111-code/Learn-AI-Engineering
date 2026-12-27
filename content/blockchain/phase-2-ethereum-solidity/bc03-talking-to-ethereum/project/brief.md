# Project 3: The shop's payment watcher

## The real problem

More and more shops take stablecoins. The customer pays, the shop ships. Between the two, somebody must answer one question many times a day: **has this order really been paid, so that we can ship it?** Most small shops answer it by looking at a block explorer, or by trusting a plugin that says "paid" as soon as anything shows up. That is how shops ship to people who paid with a fake token, who paid less than the price, or whose payment was in a block that the chain later dropped.

You build the honest version: a small program that asks an Ethereum node, checks everything that it can check itself, and tells the shop, order by order, *ship*, *wait*, *underpaid* or *unpaid*, with the refund when someone paid too much. When it cannot check, it says so, and ships nothing.

## The situation

**Ama's shop** in Accra sells phones and accessories and takes payment in **USDC on Ethereum mainnet**. (The shop, the people and the data are invented.) Each order has its own receiving address, so a payment to that address is a payment for that order. Today there are nine open orders:

- some are paid once, some in two parts, one too little, one too much,
- one was "paid" with a token that only calls itself USDC, and the same customer paid once *before* the order existed,
- one payment is in a block that the node's own chain no longer has,
- one sits exactly in the last final block, another one block later.

Kwame, who packs the orders, does not read hex. He needs one sentence per order.

## Where to build it

On your own computer, in a new GitHub repository, in **Go**, as in module 2. Everything you need is in the standard library: `net/http`, `encoding/json`, `encoding/hex`, `math/big`, `time`. Python with only the standard library is accepted by the self-check too, but the course expects Go.

Put `self_check.py` and `test_data.json` into the repository. You do not need the internet, an account or a key: the self-check starts a **practice node** on your own computer that answers JSON-RPC like a real one, with invented blocks. To try your program by hand, start it alone:

```bash
python self_check.py --node main
```

It prints the address of the practice node (something like `http://127.0.0.1:53817/`) and writes `orders.json` next to it.

## What the node offers

The practice node answers these methods, exactly as a real node does (lesson 3):

| Method | Use |
| --- | --- |
| `eth_chainId` | Ethereum mainnet is `0x1`. Anything else: stop, exit code 2, ship nothing. |
| `eth_call` | Ask the USDC contract for `decimals()` (selector `0x313ce567`). Do not write 6 into your code. |
| `eth_getBlockByNumber` | With `latest`, `finalized`, or a hex block number; the answer has `number` and `hash`. |
| `eth_getLogs` | With `fromBlock`, `toBlock`, `address` and `topics`. It refuses ranges of more than **500 blocks**. |

USDC on Ethereum mainnet is the contract `0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48`. Check it against Circle's own page yourself (it is in this module's resources). The Transfer event's topic is `keccak256("Transfer(address,address,uint256)")`; compute it with your code from exercise 2 and compare.

In one situation, the node is **busy**: it answers HTTP 429 a few times before it answers. Wait, and wait longer each time.

## What counts as paid

For each order, look at USDC Transfers **to the order's address**, from the order's `created_block` up to `latest`:

- Only logs written by the USDC contract count, of the right shape: three topics and one word of data (lesson 4).
- Only logs whose block the node's chain still has: ask for the block at that number, and compare its hash with the log's `blockHash` (lesson 5).
- A payment in a block up to `finalized` (included) is **final**. A payment after it is **pending**.

Then:

| Status | When |
| --- | --- |
| `ship` | the final payments reach the price |
| `wait` | final and pending together reach the price, final alone does not |
| `underpaid` | something arrived, but less than the price |
| `unpaid` | nothing that counts arrived |

When the status is `ship` and the final payments are more than the price, the difference is the **refund**. Amounts are whole units of the token (for USDC, millionths), and the prices in `orders.json` are decimal text such as `"10.75"`. A price that the token cannot pay exactly, such as `"0.0000001"`, is an error, not something to round.

## What you build

```text
paywatch/
  go.mod, main.go, node.go, watch.go, main_test.go     (split it as you like)
  README.md      how to use it, what ship means, what it does not check
  runbook.md     one page for the shop
  self_check.py, test_data.json, self_check.txt
```

One command:

```text
paywatch RPC_URL ORDERS.json [--json]
```

With `--json`, it prints one JSON object:

```text
{"latest": 26401200, "finalized": 26401136, "decimals": 6,
 "orders": [{"order": "A-1001", "status": "ship", "finalized": "25000000", "pending": "0", "refund": "0"}]}
```

`finalized`, `pending` and `refund` are whole units, as text, so that no language turns them into a float.

Without `--json`, it prints one sentence per order that Kwame can act on, with amounts in USDC (`10.75`, not `10750000`), and tells him when to give money back.

The exit code is 0 when it could check, even if nothing may be shipped, and 2 when it could not: wrong arguments, a missing or broken orders file, a bad address or price, the wrong network, a node that does not answer or stays busy. *"I could not check" must never sound like "unpaid", and never like "ship".*

**Never put a provider's URL with a key, or any private key, into the repository.** The program only reads; it needs no key at all. The self-check looks for `.env` and key files in your whole history.

### Your own tests

At least ten, in Go. Test against a fake node made with `net/http/httptest` (lesson 3 shows one), so that your tests need no internet. One for each rule of *What counts as paid*, and one for each edge: a payment exactly in the finalized block, one block after it, a log in the last block of a 500-block piece, a fake token with the right topic, an NFT-shaped log, a stale block hash, a price with too many decimals, a node that says 429 three times.

### Two pages for people

- **README.md**, with the headings *How to use it*, *What ship means* and *What it does not check*. Does `ship` mean that the money can never be taken back? Whose USDC is it (Circle can freeze addresses)? What if the node lies? What about payments before the order, or to the wrong address?
- **runbook.md**, one page for the shop: what to do with each status, how to give a refund, what to do when the watcher says it cannot check, what to do when `latest − finalized` grows far beyond its usual 64 to 96 blocks (finality stopped, as in May 2023), and why nobody ever copies a customer's address from the transaction history (lesson 6).

## Before you submit

```bash
python self_check.py
```

It builds your program, starts the practice node for four situations (the main day, a busy node, the same chain 20 minutes later, and a node of the Sepolia test network), checks the finalized block and every order, tries wrong input, checks your repository, and writes `self_check.txt`. It tells you *what* is wrong, not the answer. When everything passes, commit that file too. Then read your program's sentences aloud to somebody who does not code, and ask what they would do with each order.

## A plan for the work (18 hours)

| Hours | What |
| --- | --- |
| 2 | Repository, `--node main`, a JSON-RPC client that sends one request and reads one answer strictly |
| 2 | Chain ID, decimals with `eth_call`, latest and finalized |
| 3 | Log queries in pieces of 500, the shape and the contract of each log |
| 2 | The block hash check, final and pending |
| 2 | Decisions, refunds, prices as decimal text |
| 1 | The busy node: retries with growing waits, and a limit |
| 3 | Your own tests with a fake node, wrong input, sentences |
| 3 | README, runbook, and the test with a real person |

## Out of scope

Sending transactions, private keys, other tokens than USDC, other networks, a database, a web page, watching forever. In module 8 (back ends and indexing), the same watcher runs all the time, remembers what it saw and survives restarts; this one is the core that must be right first.
