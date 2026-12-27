---
id: c06
title: Reading money safely
minutes: 75
---

## Concept

A token is not a coin that sits in your wallet. It is a **contract with a ledger**: a table inside the contract that says how many units each address has. When someone "sends you USDC", they ask the USDC contract to move a number from their row to yours. Your balance exists only inside that one contract.

This has three consequences that every program reading money must respect:

1. **A token's name means nothing.** Anybody can deploy a contract called "USD Coin" with the symbol "USDC" and 6 decimals, in a minute, for a few dollars. The only identity a token has is its **contract address**. Take it from the issuer's own documentation (for USDC, Circle's list of addresses), write it in your code, and check it on every log. Each network has its own address: USDC on Sepolia is a different contract from USDC on mainnet.
2. **Some people can change the rules.** USDC is an *upgradeable* contract run by Circle, and Circle can freeze an address so that it can no longer send. That is a feature for law enforcement and a risk for you: a balance of a centralized stablecoin depends on its issuer, not only on the chain.
3. **Permission to spend is a separate thing.** With `approve(spender, amount)` you let another address, usually a contract, take tokens from you later with `transferFrom`. Apps ask for this all the time (an exchange contract needs it to swap your tokens). An approval stays until you take it back, and many apps ask for an **unlimited** amount.

Defending money on Ethereum is mostly about these three: knowing *which* contract, knowing *who else* can act, and knowing *what you allowed*.

## Deep dive

**Fake tokens and fake transfers.** The most common trick against shops and wallets is not breaking cryptography. It is making a log look like a payment. A scam contract emits `Transfer` events with your address as the receiver: the topic, the shape and the amount all look right (lesson 4). Only the `address` field of the log gives it away. A shop that checks the contract address on every log, against one written in its own code, is immune. A shop that "looks up the token by its symbol" is not.

**Address poisoning.** People copy addresses from their own transaction history. So scammers fill that history with look-alikes. They generate an address whose first and last characters match one you pay often (`0x5b38…ddc4`), then send you a transfer of 0 tokens, or of a fake token, from it, or even make a 0-value `transferFrom` that looks like it came *from you*. Next time you copy "the address you paid last week" from the list, you copy theirs. On 3 May 2024, a trader sent 1,155 WBTC, about 68 million dollars, to such an address after the attacker had placed a look-alike in their history; the attacker returned the funds days later, after public pressure, which almost never happens. The defences: an address book, never the history; compare the *whole* address, not the ends; and in your own tools, hide transfers of 0 and transfers of unknown tokens.

**Approvals are where wallets are drained.** A *drainer* site looks like a mint or an airdrop. It asks you to approve a contract, and once you do, it calls `transferFrom` and empties everything you allowed. Worse, with **EIP-2612 `permit`**, the approval is a *signed message*, not a transaction: signing it costs no gas and looks harmless, and the attacker submits it later. And Uniswap's *Permit2* contract lets one signature cover many tokens. Defender rules: read what you sign (good wallets now decode `permit` messages); give exact amounts, not unlimited ones, to apps you use once; check and revoke old approvals regularly (block explorers and tools such as Revoke.cash show them); and a shop's hot wallet approves nothing it was not built to approve.

**Not every token is plain.** A *fee-on-transfer* token takes a cut on each transfer, so you receive less than the sender sent. A *rebasing* token changes everybody's balance on its own (some staking tokens do). A token can be paused. Code that adds up `Transfer` amounts gets these wrong. If you accept such tokens, measure what actually arrived (the balance before and after) instead of trusting the amount in a log. Your project accepts only USDC, which is none of these, and says so in its README.

**`eth_call` reads, but it does not prove.** When your program asks a token for `decimals()` or `balanceOf()`, it runs the contract's code on the node. For the one contract you pinned, that is fine. For an unknown contract, the answer is whatever its author wrote: it can claim 6 decimals today and 18 tomorrow. Read the decimals of your pinned token once, compare them with what the issuer publishes, and alarm if they ever change.

**Keys and URLs.** A shop that only *reads* needs no private key at all, and should have none on the server. The watcher in your project holds only a node URL. Keep even that out of the repository: a leaked provider key costs money, and a leaked private key costs everything.

## Technical example

Pinning the tokens you accept, and refusing everything else, case-insensitively:

```python
ACCEPTED = {   # chain id -> the USDC contract on that chain, from Circle's documentation
    1: "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48",
    11155111: "0x1c7d4b196cb0c7b01d743fbc6116a902379c7238",
}


def is_usdc(chain_id, contract):
    return ACCEPTED.get(chain_id) == contract.lower()


print(is_usdc(1, "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"))
print(is_usdc(1, "0x1c7D4B196Cb0C7B01d743Fbc6116a902379C7238"), "(the Sepolia contract, asked on mainnet)")
print(is_usdc(1, "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb49"), "(one digit different)")
```

It prints:

```text
True
False (the Sepolia contract, asked on mainnet)
False (one digit different)
```

Spotting a poisoned history. The shop paid its supplier twice, and two strangers slipped in between:

```python
supplier = "0x5b38da6a701c568545dcfcb03fcb875f56beddc4"
history = [
    ("0x5b38da6a701c568545dcfcb03fcb875f56beddc4", 2_500_000_000),
    ("0x5b38e7f1c09a24d88b31a0cc5e0f6a1b9c3eddc4", 0),
    ("0x5b38da6a701c568545dcfcb03fcb875f56beddc4", 1_000_000_000),
    ("0x5b38aa0b2a8e4c3d1f9b7e6d5c4b3a2f1e0dddc4", 1),
]


def looks_like(a, b):
    return a != b and a[:6] == b[:6] and a[-4:] == b[-4:]


for address, units in history:
    note = "known supplier" if address == supplier else "LOOK-ALIKE, never pay this" if looks_like(address, supplier) else "unknown"
    whole, rest = divmod(units, 10**6)
    print(address[:6] + "…" + address[-4:], f"{whole:>5}.{rest:06d} USDC", note)
```

It prints:

```text
0x5b38…ddc4  2500.000000 USDC known supplier
0x5b38…ddc4     0.000000 USDC LOOK-ALIKE, never pay this
0x5b38…ddc4  1000.000000 USDC known supplier
0x5b38…ddc4     0.000001 USDC LOOK-ALIKE, never pay this
```

All four entries look the same when shortened. Only the full address tells them apart.

Reading an approval and judging it, in Go. An allowance of 2²⁵⁶ − 1 is the usual "unlimited":

```go
package main

import (
	"fmt"
	"math/big"
)

func main() {
	unlimited := new(big.Int).Sub(new(big.Int).Lsh(big.NewInt(1), 256), big.NewInt(1))
	balance := big.NewInt(2_500_000_000) // 2,500 USDC in units
	for _, allowance := range []*big.Int{big.NewInt(0), big.NewInt(25_000_000), unlimited} {
		switch {
		case allowance.Sign() == 0:
			fmt.Println("no approval: nothing can be taken")
		case allowance.Cmp(balance) >= 0:
			fmt.Println("this spender can take everything, now and later:", len(allowance.String()), "digits")
		default:
			fmt.Println("this spender can take at most", allowance, "units")
		}
	}
}
```

It prints:

```text
no approval: nothing can be taken
this spender can take at most 25000000 units
this spender can take everything, now and later: 78 digits
```

## Real-life scenario

Adaeze runs payouts for a small team of freelancers, paid in USDC every Friday. She copies each freelancer's address from the wallet's recent activity, because that is quick.

One Friday, a 0 USDC transfer appears in the list, from an address that starts and ends like Tunde's. Adaeze copies it and sends 1,800 USDC. Tunde never receives it, and the money cannot be recovered: nobody can undo a transfer on Ethereum, and the scammer's address leads nowhere.

*What if* she had kept an address book, checked once with each freelancer on a call when they joined? The look-alike would have been just noise in the history.

*What if* her wallet had hidden transfers of 0 and of unknown tokens? Many wallets now do; the poisoned entry would never have shown.

*What if*, the same week, she had connected her wallet to an "airdrop" site and signed a message that looked like a login? If it was a `permit` for USDC, the site could take her whole balance at any time. A look at her approvals, and revoking the unknown one, would have closed the door before anything was taken.

## Common mistakes

- Identifying a token by its name or symbol instead of its contract address.
- Using one address for "USDC" on every network.
- Copying addresses from the transaction history, and comparing only the first and last characters.
- Counting transfers of 0, or transfers from unknown contracts, as activity.
- Giving unlimited approvals to apps you use once, and never revoking them.
- Signing a message without reading it because "signing is free".
- Trusting `decimals()` from a contract you did not choose.
- Keeping a private key on a server that only needs to read.

## Check yourself

1. Why can anybody make a token called USDC, and what stops your shop from being fooled?
2. Describe address poisoning in two sentences. Name two defences.
3. What does `approve(spender, amount)` allow, and for how long?
4. Why is a `permit` signature as dangerous as an approval transaction, although it costs no gas?
5. A token takes 1% on every transfer. Someone sends you 100 of it. What does the log say, and what do you have?

## Sources

Composed from the ERC-20 standard (EIP-20) and EIP-2612 (*permit*), Uniswap's documentation of Permit2, Circle's documentation of USDC contract addresses and of its freezing policy, the OpenZeppelin documentation of ERC-20 and `SafeERC20`, the ethereum.org page *Smart contract security*, and CoinDesk's report of the 1,155 WBTC address-poisoning loss of 3 May 2024. The addresses in the examples are invented, except the two USDC contracts.
