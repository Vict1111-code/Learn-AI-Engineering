---
id: c04
title: "Calls and events: reading what a contract says"
minutes: 80
---

## Concept

A contract is code that lives at an address. To ask it something, you do not send words. You send **bytes**, in a fixed layout called the **ABI** (*application binary interface*). Every Ethereum tool, from a wallet to a block explorer, speaks it.

A call has two parts:

1. **The selector**: the first 4 bytes of the keccak256 hash of the function's signature, written without spaces or names. `balanceOf(address)` gives `0x70a08231`. `transfer(address,uint256)` gives `0xa9059cbb`.
2. **The arguments**: each one padded to a **word** of 32 bytes. An address is 20 bytes, so it gets 12 zero bytes in front. A number is written big-endian and padded with zeros on the left.

So "how much USDC does address `0x6ac7…dbf0` have?" is the call data `0x70a08231` followed by one word, and the answer is one word too: a whole number of the token's smallest units.

Contracts also **speak without being asked**. When something happens, such as a token transfer, the contract writes an **event** into the receipt of the transaction. The node keeps these as **logs**. A log has three parts:

| Part | What it holds |
| --- | --- |
| `address` | The contract that wrote the log. This is the only part that nobody can fake. |
| `topics` | Up to 4 words. `topics[0]` is the keccak256 of the event's signature. The others are the arguments marked `indexed`. |
| `data` | The other arguments, as words. |

The ERC-20 event `Transfer(address indexed from, address indexed to, uint256 value)` has the topic `0xddf252ad…b3ef`. So a USDC transfer is a log with `address` = the USDC contract, `topics` = [that topic, the sender, the receiver], and `data` = one word with the amount. This is exactly what your payment watcher reads.

## Deep dive

**Why logs, and not storage?** Reading a balance tells you *how much* an address has now. It does not tell you *who paid, when, and for what*. Logs are the history. They are also cheap for the contract to write and cannot be read by other contracts, so they exist only for the outside world: for you.

**`indexed` decides where an argument lives.** Indexed arguments go into topics, so a node can filter on them fast: "every Transfer *to* this address" is one `eth_getLogs` with `topics: [TRANSFER, null, <your address as a word>]`. The `null` means "any sender". Non-indexed arguments go into `data` and cannot be filtered on.

**The same topic does not mean the same event.** The NFT standard ERC-721 also has `Transfer(address indexed from, address indexed to, uint256 indexed tokenId)`. Its signature, and so its topic, is exactly the same as ERC-20's, because the names and the word `indexed` are not part of the signature. But its third argument is indexed: an NFT transfer has **4 topics and empty data**. A watcher that reads "the amount" from `data` without checking the shape will crash, or worse, read garbage. Check the number of topics and the length of `data` before you trust a log.

**Anybody can write any event.** A contract you have never heard of can emit a log with the Transfer topic, your shop's address in `topics[2]`, and a million in `data`. Nothing on the chain stops it; the log is correct, it just does not come from USDC. That is why `address` is the field that matters most: compare it with the one contract address you trust, written in your code, and ignore everything else. Lesson 6 shows the tricks built on this.

**A reverted transaction writes no logs.** If the transfer fails (the sender did not have enough), the whole transaction is undone, and its logs disappear with it. So a Transfer log means the transfer happened, *in that block*. Whether that block stays in the chain is lesson 5.

**Dynamic types use offsets.** A `string` or `bytes` answer does not fit in one word. The answer starts with a word that says *where* the value begins (an offset in bytes), then at that place a word with the length, then the bytes, padded to a whole number of words. `symbol()` on USDC answers this way.

**Four bytes can collide.** A selector is only 4 bytes, so two different signatures can share one. Inside one contract the compiler refuses it, but a *proxy* contract and the contract behind it can each have a function with the same selector, and a call meant for one reaches the other. Auditors check for this "function clashing" (module 12). For you, the lesson is simpler: a selector names a function only together with the contract you call.

**Not every token follows the standard to the letter.** The ERC-20 standard says `transfer` returns `true`. Some old, very large tokens (USDT on mainnet is the famous one) return nothing at all. Code that insists on reading a `true` fails with them; libraries such as OpenZeppelin's `SafeERC20` accept both. Reading events is safer than trusting return values.

## Technical example

Building the call data for `balanceOf`, and reading its answer. The selectors are written in; exercise 2 computes them with keccak256.

```python
BALANCE_OF = "70a08231"


def word_address(address):
    hexpart = address.lower().removeprefix("0x")
    assert len(hexpart) == 40, "an address is 20 bytes"
    return "0" * 24 + hexpart


def word_uint(n):
    return format(n, "064x")


call_data = "0x" + BALANCE_OF + word_address("0x6ac7ea33f8831ea9dcc53393aaa88b25a785dbf0")
print(call_data)
print("bytes:", (len(call_data) - 2) // 2)

answer = "0x" + word_uint(1_250_000_000)          # what a node might return
units = int(answer, 16)
whole, rest = divmod(units, 10**6)
print(f"balance: {units} units = {whole}.{rest:06d} USDC")
```

It prints:

```text
0x70a082310000000000000000000000006ac7ea33f8831ea9dcc53393aaa88b25a785dbf0
bytes: 36
balance: 1250000000 units = 1250.000000 USDC
```

Reading a string answer, here what `symbol()` on USDC returns. Follow the offset, then the length:

```python
answer = ("0x"
          "0000000000000000000000000000000000000000000000000000000000000020"
          "0000000000000000000000000000000000000000000000000000000000000004"
          "5553444300000000000000000000000000000000000000000000000000000000")
raw = bytes.fromhex(answer[2:])
offset = int.from_bytes(raw[0:32], "big")
length = int.from_bytes(raw[offset:offset + 32], "big")
print("offset", offset, "length", length, "->", raw[offset + 32:offset + 32 + length].decode())
```

It prints:

```text
offset 32 length 4 -> USDC
```

Reading a Transfer log strictly: right contract, right event, right shape, then the values.

```python
USDC = "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48"
TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"


def read_transfer(log):
    if log["address"].lower() != USDC:
        return "ignored: not the USDC contract"
    if len(log["topics"]) != 3 or log["topics"][0] != TRANSFER:
        return "ignored: not an ERC-20 Transfer"
    if len(log["data"]) != 2 + 64:
        return "ignored: data is not exactly one word"
    sender = "0x" + log["topics"][1][-40:]
    receiver = "0x" + log["topics"][2][-40:]
    whole, rest = divmod(int(log["data"], 16), 10**6)
    return f"{whole}.{rest:06d} USDC from {sender[:8]}… to {receiver[:8]}…"


shop = "000000000000000000000000" + "5b38da6a701c568545dcfcb03fcb875f56beddc4"
payer = "000000000000000000000000" + "ab8483f64d9c6d1ecf9b849ae677dd3315835cb2"
good = {"address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", "topics": [TRANSFER, "0x" + payer, "0x" + shop], "data": "0x" + format(25_000_000, "064x")}
fake = dict(good, address="0x1111111111111111111111111111111111111111")
nft = dict(good, topics=[TRANSFER, "0x" + payer, "0x" + shop, "0x" + format(7, "064x")], data="0x")
for log in (good, fake, nft):
    print(read_transfer(log))
```

It prints:

```text
25.000000 USDC from 0xab8483… to 0x5b38da…
ignored: not the USDC contract
ignored: not an ERC-20 Transfer
```

The same reading in Go. `math/big` holds a full 256-bit word, which no built-in integer type can:

```go
package main

import (
	"encoding/hex"
	"fmt"
	"math/big"
	"strings"
)

func main() {
	data := "0x" + strings.Repeat("0", 56) + "017d7840" // 25 000 000
	raw, err := hex.DecodeString(strings.TrimPrefix(data, "0x"))
	if err != nil || len(raw) != 32 {
		fmt.Println("not one word")
		return
	}
	value := new(big.Int).SetBytes(raw)
	whole, rest := new(big.Int).DivMod(value, big.NewInt(1_000_000), new(big.Int))
	fmt.Printf("%s units = %s.%06d USDC\n", value, whole, rest.Int64())

	huge := new(big.Int).Lsh(big.NewInt(1), 255) // a number no int64 can hold
	fmt.Println("2^255 has", len(huge.String()), "digits")
}
```

It prints:

```text
25000000 units = 25.000000 USDC
2^255 has 77 digits
```

## Real-life scenario

Ngozi's team runs a dashboard that counts how much of a token flows into their treasury each day. They filter logs by the Transfer topic and their treasury address in `topics[2]`, and they do not filter by contract address, because "we want to see all tokens".

One morning the dashboard shows the treasury received 4 billion dollars overnight. Nobody sent anything real. A stranger had deployed a worthless token named like a famous one and emitted Transfer logs to the treasury, to make it look busy and lure people into trading it.

*What if* the team had kept a short list of token contracts they care about, each with its decimals read once from the chain? The fake logs would never have reached the dashboard.

*What if* they had also received an NFT? Its log has the same first topic and four topics in all. Their code read `data` as the amount, found it empty, and crashed the whole daily job. A check of the shape would have skipped that one log and kept the rest.

*What if* their accountant had used the dashboard for tax figures? Wrong numbers in a report are worse than no report: every figure that counts money must come from a contract you chose on purpose.

## Common mistakes

- Filtering logs by topic only, without the contract `address`.
- Reading the amount without checking the number of topics and the length of `data` (ERC-721 shares the Transfer topic).
- Computing a selector from a signature with spaces, argument names or `uint` instead of `uint256`.
- Reading a 256-bit word into a float or a 64-bit integer.
- Reading the last 40 hex digits of a topic as an address without checking that the first 24 are zeros.
- Assuming every token's `transfer` returns `true`.
- Thinking a log proves a block is final.

## Check yourself

1. Write the call data for `balanceOf` of address `0x5b38…ddc4` (you may shorten the middle). How many bytes is it?
2. Which part of a log can no other contract fake, and why?
3. An ERC-20 transfer and an NFT transfer have the same `topics[0]`. How do you tell them apart?
4. Why does `eth_getLogs` let you filter on the receiver, but not on the amount?
5. A transaction that sent USDC failed. How many Transfer logs does it leave behind?

## Sources

Composed from the Solidity documentation (*Contract ABI Specification*), the ERC-20 and ERC-721 standards (EIP-20, EIP-721), the ethereum.org pages *Transactions* and *Events and logs*, the OpenZeppelin documentation of `SafeERC20`, and Circle's list of USDC contract addresses. The addresses of the shop and the payer are invented.
