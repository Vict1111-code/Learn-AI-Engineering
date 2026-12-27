---
id: c03
title: Talking to a node with JSON-RPC
minutes: 75
---

## Concept

Your program does not "connect to Ethereum". It connects to **one node**: a program such as Geth or Nethermind (the *execution client*), running next to a *consensus client* such as Lighthouse or Teku, that follows the chain and keeps the state. Every node offers the same small language over HTTP: **JSON-RPC**. You send a question as JSON, and the node answers as JSON.

```text
→ {"jsonrpc": "2.0", "id": 1, "method": "eth_chainId", "params": []}
← {"jsonrpc": "2.0", "id": 1, "result": "0x1"}
```

A handful of methods answer most questions:

| Method | Question |
| --- | --- |
| `eth_chainId` | Which network are you on? |
| `eth_blockNumber` | What is your newest block? |
| `eth_getBlockByNumber` | Show me a block (by number, or by a tag: `latest`, `safe`, `finalized`) |
| `eth_getBalance` | How much Ether does this address have? |
| `eth_call` | Run this contract function for me, without a transaction, and tell me the result |
| `eth_getLogs` | Show me the events that match this filter |
| `eth_getTransactionReceipt` | Did this transaction succeed, and what did it log? |
| `eth_sendRawTransaction` | Here is a signed transaction: pass it on |

Numbers and bytes travel as hex text: quantities without leading zeros (`"0x1a"`, and zero is `"0x0"`), data as `0x` and an even number of hex digits. Errors come back inside a normal answer, with a code and a message, not as a broken connection.

Where does the node come from? You can run your own (a few hundred GB of disk for a full node, more for an archive node), or rent access from a **provider** such as Infura or Alchemy, who give you a URL with a secret key in it. Running your own is more work and more trust; renting is easy and makes you depend on somebody else's answers.

## Deep dive

**A node is a witness, not a judge.** Whatever it answers, your program believes, unless it checks. A provider can be wrong (a bug, a node that has fallen behind, a load balancer that sends two of your questions to two different machines with different views of the chain), and in the worst case it can lie. The defences are boring and they work: check the chain ID before anything else; ask for `finalized` rather than `latest` when money depends on it; when you get a log from block *n*, ask the same node for block *n* and check that the hash matches (your project does this); for large amounts, ask two independent sources.

**Providers have limits.** Most refuse an `eth_getLogs` over too many blocks at once (often a few thousand, sometimes 500), or with too many results. They answer HTTP 429 (*too many requests*) when you ask too fast. A program that does not split its queries breaks on the first busy day; one that retries without waiting longer each time makes it worse. Your project meets both: the practice node refuses ranges over 500 blocks, and in one situation it says "too many requests" three times before it answers.

**Your provider's URL is a secret.** `https://mainnet.infura.io/v3/2f1a…` contains a key that pays for your requests. Committed to GitHub, it is found by bots within minutes. Keep it in an environment variable or a file that `.gitignore` excludes; the self-check of your project looks for `.env` files in your history.

**Read is free, write is not.** Every method above except `eth_sendRawTransaction` only reads, costs no gas, and changes nothing. `eth_call` even runs contract code, on the node, and throws the result away. This is how your watcher can ask the USDC contract for its decimals without paying anything.

**Pending, latest, safe, finalized.** The tag decides *which state* you are asking about. `latest` is the newest block, which can still be replaced. `finalized` is the newest block that the validators have finalized (lesson 5). A shop that reads balances at `latest` and ships, reads a world that may not exist in a minute.

## Technical example

Building a request, and reading answers strictly. No network is needed to see the shape:

```python
import json
import re


def request(id, method, *params):
    return json.dumps({"jsonrpc": "2.0", "id": id, "method": method, "params": list(params)})


def quantity(text):
    if not re.fullmatch(r"0x(0|[1-9a-f][0-9a-f]*)", text):
        raise ValueError(f"not a quantity: {text!r}")
    return int(text, 16)


print(request(1, "eth_getBlockByNumber", "finalized", False))
for answer in ('{"jsonrpc":"2.0","id":1,"result":{"number":"0x192d540","hash":"0xab12"}}',
               '{"jsonrpc":"2.0","id":2,"error":{"code":-32005,"message":"query exceeds the maximum block range of 500"}}'):
    a = json.loads(answer)
    if "error" in a:
        print("the node refused:", a["error"]["message"])
    else:
        print("finalized block:", quantity(a["result"]["number"]))
for text in ("0x0", "0x01", "0x"):
    try:
        print(text, "->", quantity(text))
    except ValueError as e:
        print(e)
```

It prints:

```text
{"jsonrpc": "2.0", "id": 1, "method": "eth_getBlockByNumber", "params": ["finalized", false]}
finalized block: 26400064
the node refused: query exceeds the maximum block range of 500
0x0 -> 0
not a quantity: '0x01'
not a quantity: '0x'
```

Splitting a long range into pieces that a provider accepts, with no block lost and none asked twice:

```python
def pieces(start, end, size=500):
    while start <= end:
        stop = min(start + size - 1, end)
        yield start, stop
        start = stop + 1


p = list(pieces(26_400_100, 26_401_200))
print(p)
print("blocks covered:", sum(b - a + 1 for a, b in p), "of", 26_401_200 - 26_400_100 + 1)
```

It prints:

```text
[(26400100, 26400599), (26400600, 26401099), (26401100, 26401200)]
blocks covered: 1101 of 1101
```

In Go, a real HTTP round trip against a small fake node made with `net/http/httptest`. Tests of your project can do exactly this, without the internet:

```go
package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
)

func main() {
	node := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		var req struct {
			ID     int    `json:"id"`
			Method string `json:"method"`
		}
		json.NewDecoder(r.Body).Decode(&req)
		json.NewEncoder(w).Encode(map[string]any{"jsonrpc": "2.0", "id": req.ID, "result": "0x1"})
	}))
	defer node.Close()

	body, _ := json.Marshal(map[string]any{"jsonrpc": "2.0", "id": 1, "method": "eth_chainId", "params": []any{}})
	resp, err := http.Post(node.URL, "application/json", bytes.NewReader(body))
	if err != nil {
		fmt.Println(err)
		return
	}
	defer resp.Body.Close()
	var answer struct {
		Result string `json:"result"`
	}
	json.NewDecoder(resp.Body).Decode(&answer)
	fmt.Println("chain id:", answer.Result)
}
```

It prints:

```text
chain id: 0x1
```

## Real-life scenario

Kofi's payment service uses one provider's free plan. On a busy Saturday, the provider answers half of his requests with HTTP 429. His code treats every error as "no payment yet", so for an hour, every customer who paid sees "waiting", and many pay a second time from another wallet.

*What if* his code had told "the node could not answer" apart from "the node says there is no payment"? The page would have said "we cannot check payments right now, please do not pay again", and nobody would have paid twice. **"I don't know" must never look like "no".**

*What if* he had switched to a second provider automatically? Better, but only if he checks that both are on the same chain and roughly the same block. Two providers that disagree are a warning, not two answers to choose from.

*What if* his provider's URL had been in a public repository? Somebody else's bot would have used up his plan's requests, and the 429s would have started on a quiet Tuesday instead.

## Common mistakes

- Not checking `eth_chainId` first, and reading a test network as if it were mainnet.
- Parsing quantities loosely (`int(x, 0)` accepts `"0x01"` and much more).
- Treating an error answer, or a timeout, as an empty result.
- One giant `eth_getLogs` over a whole year.
- Retrying at once, forever, when the node says 429.
- Committing the provider's URL with its key.
- Reading `latest` and treating it as final.

## Check yourself

1. Which two methods would you call to learn the newest *final* block number of a node?
2. Why is `"0x01"` not a correct quantity, and why should a strict program care?
3. A provider refuses your log query. Name two possible reasons, and what you do about each.
4. Why is a node "a witness, not a judge"? Name one check against a wrong answer.
5. What is the difference between `eth_call` and sending a transaction?

## Sources

Composed from the Ethereum JSON-RPC specification (ethereum.org, *JSON-RPC API*, and the execution-apis repository), the documentation of go-ethereum and of the `net/http/httptest` package, the ethereum.org page *Nodes and clients*, and the published limits of large node providers for `eth_getLogs`. The block numbers in the examples are invented.
