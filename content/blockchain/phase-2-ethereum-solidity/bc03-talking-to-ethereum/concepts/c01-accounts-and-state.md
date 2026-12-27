---
id: c01
title: Accounts and the world state
minutes: 70
---

## Concept

Bitcoin keeps a pile of coins (module 2). Ethereum keeps something closer to a bank's ledger: a list of **accounts**, each with a balance. But it is a strange bank. Anybody can open an account without asking, and some accounts are not people at all: they are **programs** that hold money and follow their code exactly.

There are two kinds of account:

| Kind | Who controls it | What it has |
| --- | --- | --- |
| **Externally owned account** (EOA) | whoever holds its private key | a balance in Ether, and a **nonce** (how many transactions it has sent) |
| **Contract account** | nobody: only its code | a balance, a nonce, **code**, and **storage** (its own long-lived variables) |

An address is 20 bytes. For a person's account, it comes from the public key (module 1, lesson 5). For a contract, it comes from the address that created it and that creator's nonce at the time.

All accounts together are the **world state**. Every block changes the state: Ada's balance goes down by 1 Ether, Musa's goes up, the USDC contract's storage now says that Ene has 25 more. The block header carries one fingerprint of the whole state after the block (the *state root*, the root of a Merkle tree of all accounts), so anybody can prove what the state was, as with the Merkle root of transactions in module 2.

Why accounts instead of coins? Because contracts need to *remember*: a savings circle must know who has paid this month, a token must know everybody's balance. Accounts with storage make that natural. The price is that you can no longer look at a coin and see its whole history; you must ask the state.

## Deep dive

**The nonce, again, and why it matters.** An account's nonce counts its transactions: 0, 1, 2, … Each transaction carries the nonce it expects, and the network accepts it only if it is exactly the next one. This does two jobs that Bitcoin's coins did automatically: it stops anybody from sending your signed transaction a second time (*replay*), and it fixes the order of your transactions. A gap stops everything after it (exercise 6).

**Ether and wei.** Balances are whole numbers of **wei**. One Ether is 10¹⁸ wei. Every tool shows Ether with a decimal point, but the chain itself only knows whole numbers, exactly like satoshis in Bitcoin. Tokens such as USDC are not balances of accounts at all: they are numbers in the **storage of the token's contract**, which keeps a table "address → amount". When "you have 25 USDC", the USDC contract's table says so. This is why reading a token payment means asking the token contract, or reading the events it writes (lesson 4).

**Contract addresses are predictable.** A new contract's address is the last 20 bytes of keccak-256 of the creator's address and nonce, packed in a format called RLP. So you can know a contract's address *before* it exists. This is useful (a factory can tell you where it will deploy) and dangerous: people have sent money to an address on one network that only existed on another network, where somebody else could later create a contract at exactly that place.

**No "from" in the past.** Ethereum nodes usually keep the full state only for recent blocks. Asking "what was Ama's balance in block 10,000,000?" needs an *archive node*, which keeps every old state and needs many terabytes. A normal full node answers questions about the present well and about the distant past badly. Your project asks only about recent blocks.

## Technical example

The account model in a few lines. A transfer checks the nonce and the balance, and changes two accounts:

```python
state = {"ada": {"balance": 3 * 10**18, "nonce": 7}, "musa": {"balance": 0, "nonce": 0}}


def send(state, sender, to, value, nonce):
    a = state[sender]
    if nonce != a["nonce"]:
        return f"refused: expected nonce {a['nonce']}, got {nonce}"
    if value > a["balance"]:
        return "refused: not enough Ether"
    a["balance"] -= value
    a["nonce"] += 1
    state.setdefault(to, {"balance": 0, "nonce": 0})["balance"] += value
    return "done"


print(send(state, "ada", "musa", 10**18, 7))
print(send(state, "ada", "musa", 10**18, 7))       # the same signed transaction, sent again
print(send(state, "ada", "musa", 10**18, 8))
print({k: (v["balance"] / 10**18, v["nonce"]) for k, v in state.items()})
```

It prints:

```text
done
refused: expected nonce 8, got 7
done
{'ada': (1.0, 9), 'musa': (2.0, 0)}
```

The second line is the replay that the nonce stops. (The last line divides by 10¹⁸ only to show the result to a person. A program that holds money never does that.)

Now a contract's address, from its creator and nonce. This is the real rule, with keccak-256 (the same function as in exercise 2):

```python
def contract_address(creator_hex, nonce):
    # RLP of [creator, nonce], for nonces up to 127
    creator = bytes.fromhex(creator_hex[2:])
    n = b"\x80" if nonce == 0 else bytes([nonce])
    payload = bytes([0x80 + 20]) + creator + n
    return "0x" + keccak256(bytes([0xC0 + len(payload)]) + payload)[12:].hex()


def keccak256(data: bytes) -> bytes:
    """The keccak-256 of exercise 2: the hash function of Ethereum, not SHA3-256."""
    mask, lanes = (1 << 64) - 1, [0] * 25
    data += b"\x01" + b"\x00" * (-(len(data) + 1) % 136)
    data = data[:-1] + bytes([data[-1] | 0x80])
    for start in range(0, len(data), 136):
        for i in range(17):
            lanes[i] ^= int.from_bytes(data[start + 8 * i:start + 8 * i + 8], "little")
        r = 1
        for _ in range(24):
            c = [lanes[x] ^ lanes[x + 5] ^ lanes[x + 10] ^ lanes[x + 15] ^ lanes[x + 20] for x in range(5)]
            for i in range(25):
                d = c[(i + 1) % 5]
                lanes[i] ^= c[(i - 1) % 5] ^ (d << 1 | d >> 63) & mask
            x, y, moving = 1, 0, lanes[1]
            for t in range(24):
                x, y = y, (2 * x + 3 * y) % 5
                turn = (t + 1) * (t + 2) // 2 % 64
                lanes[x + 5 * y], moving = (moving << turn | moving >> (64 - turn)) & mask, lanes[x + 5 * y]
            for row in range(0, 25, 5):
                old = lanes[row:row + 5]
                for x in range(5):
                    lanes[row + x] = old[x] ^ ~old[(x + 1) % 5] & mask & old[(x + 2) % 5]
            for j in range(7):
                if r & 1:
                    lanes[0] ^= 1 << (2 ** j - 1)
                r = r << 1 ^ (0x171 if r & 0x80 else 0)
    return b"".join(lane.to_bytes(8, "little") for lane in lanes[:4])


creator = "0x6ac7ea33f8831ea9dcc53393aaa88b25a785dbf0"
for nonce in range(3):
    print(nonce, contract_address(creator, nonce))
```

It prints:

```text
0 0xcd234a471b72ba2f1ccf0a70fcaba648a5eecd8d
1 0x343c43a37d37dff08ae8c4a11544c718abb4fcf8
2 0xf778b86fa74e846c4f0a1fbd1335fe81c00a0c91
```

These three addresses are the ones that every Ethereum tool computes for this creator. Anybody can know where your next contract will live.

In Go, the account model is a map and a struct. With `math/big`, because balances can exceed 64 bits:

```go
package main

import (
	"errors"
	"fmt"
	"math/big"
)

type Account struct {
	Balance *big.Int
	Nonce   uint64
}

func send(state map[string]*Account, from, to string, value *big.Int, nonce uint64) error {
	a := state[from]
	if a == nil || nonce != a.Nonce {
		return errors.New("wrong nonce")
	}
	if a.Balance.Cmp(value) < 0 {
		return errors.New("not enough Ether")
	}
	if state[to] == nil {
		state[to] = &Account{Balance: new(big.Int)}
	}
	a.Balance.Sub(a.Balance, value)
	a.Nonce++
	state[to].Balance.Add(state[to].Balance, value)
	return nil
}

func main() {
	ether := new(big.Int).Exp(big.NewInt(10), big.NewInt(18), nil)
	state := map[string]*Account{"ada": {Balance: new(big.Int).Mul(big.NewInt(3), ether), Nonce: 7}}
	fmt.Println(send(state, "ada", "musa", ether, 7), send(state, "ada", "musa", ether, 7))
	fmt.Println(state["ada"].Balance, state["ada"].Nonce, state["musa"].Balance)
}
```

It prints:

```text
<nil> wrong nonce
2000000000000000000 8 1000000000000000000
```

## Real-life scenario

Ama's shop accepts Ether directly. A customer pays from his phone, and Ama's system checks her balance every minute: "balance went up by 0.05 ETH, so order 1042 is paid."

*What if* two customers pay 0.05 ETH within the same minute? The balance goes up by 0.1, and the system cannot tell which order is which. Balances say *how much*, never *who* or *why*. That is why shops give each order its own deposit address (as in your project), or read each transaction, not the balance.

*What if* a contract sends Ether to Ama as part of a bigger operation? It may not appear as a normal transaction from the customer at all: it is an *internal* transfer inside a contract's code, visible in the state change but not as a top-level transaction. A system that only reads top-level transactions misses it; a system that only reads balances cannot explain it. For tokens, the events of lesson 4 solve this cleanly.

*What if* Ama tells a customer to pay to her address "on Ethereum", and he sends from an exchange on another network that uses the same address format? The address exists on both networks, but they are different ledgers. The money is on a network that Ama's watcher never reads. Your project refuses to work on the wrong network for exactly this reason.

## Common mistakes

- Thinking that tokens are balances of accounts. They are entries in the token contract's storage.
- Treating a balance as proof that one particular order was paid.
- Dividing wei by 10¹⁸ with floats inside a program.
- Forgetting the nonce: resending a transaction with a new nonce creates a second payment, not a retry.
- Assuming that an address means the same thing on every network.
- Asking a normal node about very old state and trusting an empty or wrong answer.

## Check yourself

1. Name two things that a contract account has and a person's account does not.
2. Why can the same signed transaction not be mined twice?
3. Where is "Ene has 25 USDC" written?
4. How can anybody know the address of a contract before it is created?
5. Two customers pay the same amount to one address in the same minute. What is the problem, and what is the usual fix?

## Sources

Composed from the Ethereum documentation at ethereum.org (*Accounts*, *Transactions*, *Ethereum Virtual Machine*), *Mastering Ethereum* by Antonopoulos and Wood (chapters on accounts and contracts), the Ethereum Yellow Paper's definition of contract addresses, and the documentation of go-ethereum. The creator address and its three contract addresses are the standard example used to test this rule.
