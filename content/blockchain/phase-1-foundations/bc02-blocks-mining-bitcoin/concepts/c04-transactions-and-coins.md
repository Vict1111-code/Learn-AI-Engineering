---
id: c04
title: Transactions and coins (UTXOs)
minutes: 80
---

## Concept

Your bank keeps one number for you: your balance. Bitcoin keeps no balances at all. It keeps a list of **coins that have not been spent yet**. Each coin has an owner (whoever holds the right key) and an amount. Your "balance" is just the sum of the coins that your keys can spend, which your wallet adds up for you.

A **transaction** destroys some coins and creates new ones:

- its **inputs** point to existing coins ("the 2nd output of transaction 7f3a…"), and prove the right to spend them with a signature,
- its **outputs** create new coins, each with an amount and a lock (usually: "only the owner of this key may spend it").

A coin is always spent **whole**, like a banknote. To pay 0.5 from a coin of 0.8, you make two outputs: 0.5 to the shop and about 0.3 back to yourself. That second output is called **change**. Whatever the inputs bring and the outputs do not take is the **fee**, and the miner who includes the transaction keeps it.

```text
input:  coin of 0.80 (yours)          output 0: 0.50 → shop
                                       output 1: 0.2999 → you (change)
                                       fee:      0.0001 → the miner
```

The list of unspent coins is called the **UTXO set** (*unspent transaction outputs*). Every full node keeps it, and checking a new payment means: do these coins exist in the set, are they unspent, is the signature right, and do the outputs add up to no more than the inputs?

The first transaction of every block is special: the **coinbase**. It has no inputs, and it creates the miner's reward: a fixed *subsidy* plus all the fees of the block. The subsidy started at 50 BTC in 2009 and halves every 210,000 blocks (about four years). Since block 840,000 in April 2024, it is 3.125 BTC. That is why there will never be more than about 21 million bitcoins.

## Deep dive

**What exactly is signed.** The signature in an input does not say "I agree" in general. It signs a digest of **this transaction**: which coins it spends and which outputs it creates. Change one output by one satoshi, and the signature no longer fits. So nobody can take your signed payment and redirect it. In your project, every input signs the transaction's bytes without the signatures, and the node checks it with Ed25519 from module 1. (Bitcoin uses another curve, secp256k1, and Schnorr or ECDSA signatures, but the idea is the same.)

**Locks are small programs.** In real Bitcoin, an output's lock is a tiny script, and the input supplies the data that opens it. The most common lock says: *"show a public key whose hash is X, and a signature that this key made."* The hash X is what your **address** encodes. Your project uses exactly this rule in simple form: the address is the first 20 bytes of SHA-256 of the public key, and the node checks that the key in the input hashes to the address in the coin, and then the signature. If one of these two checks is forgotten, either strangers can spend your coins with their own keys (no address check), or anybody can spend them with no key at all (no signature check). Both happened in early, careless clones of Bitcoin.

**Why rewards wait 100 blocks.** A coinbase coin may be spent only after 100 more blocks (the *maturity*). The reason is lesson 5: a block can be undone by a reorganisation, and then its reward never existed. Any payment made from it would vanish too, together with everything built on that payment. Waiting 100 blocks makes this practically impossible. Your project uses a maturity of 5, so that the test data stays small.

**The transaction ID, and the signatures.** The ID of a transaction is the hash of its bytes. In Bitcoin's first design, those bytes included the signatures, and a signature can be changed slightly by anybody (for example, `s` can be replaced by `n − s` in ECDSA) without becoming invalid. So anybody who saw your payment on its way could broadcast a copy with **another ID**, and the copy could be mined instead. The payment still happens, but software that waited for the original ID thought that it had failed, and paid again. This is **transaction malleability**. In February 2014, the exchange Mt. Gox blamed it for missing bitcoins; later research (Decker and Wattenhofer, 2014) found that malleability attacks explained only a small part of the losses. The full fix came in 2017 with **SegWit** (BIP 141): signatures moved into a separate *witness* that the ID does not cover. Your project follows the same idea: the `txid` that inputs point to leaves the signatures out, while the block's Merkle root covers everything.

**Amounts are whole numbers.** Bitcoin counts in satoshis: 1 BTC is 100,000,000 satoshis, and no transaction can move half a satoshi. Money code never uses floating-point numbers. `0.1 + 0.2` is not `0.3` for a computer, and in a ledger "almost" is a theft.

## Technical example

A tiny UTXO set, a payment with change, and the fee:

```python
utxo = {("7f3a", 0): {"owner": "musa", "value": 80_000_000},
        ("9c21", 1): {"owner": "ada", "value": 15_000_000}}

payment = {"inputs": [("7f3a", 0)],
           "outputs": [("shop", 50_000_000), ("musa", 29_990_000)]}

total_in = sum(utxo[i]["value"] for i in payment["inputs"])
total_out = sum(v for _, v in payment["outputs"])
print("fee for the miner:", total_in - total_out, "satoshis")

for i in payment["inputs"]:
    del utxo[i]
for k, (owner, value) in enumerate(payment["outputs"]):
    utxo[("b4e0", k)] = {"owner": owner, "value": value}
print(sorted((k, v["owner"], v["value"]) for k, v in utxo.items()))
print("musa can spend:", sum(v["value"] for v in utxo.values() if v["owner"] == "musa"))
```

It prints:

```text
fee for the miner: 10000 satoshis
[(('9c21', 1), 'ada', 15000000), (('b4e0', 0), 'shop', 50000000), (('b4e0', 1), 'musa', 29990000)]
musa can spend: 29990000
```

Musa's "balance" was never stored. It is the sum of the coins that he owns, computed when somebody asks.

Why floats have no place in money:

```python
print(0.1 + 0.2 == 0.3)
print(0.1 + 0.2)
print(10_000_000 + 20_000_000 == 30_000_000)
```

It prints:

```text
False
0.30000000000000004
True
```

In Go, an `int64` holds up to about 92 billion BTC in satoshis. Adding without care can **overflow** and wrap around to a negative number, which is exactly the bug of 2010 that lesson 6 tells. Check before you add:

```go
package main

import (
	"errors"
	"fmt"
	"math"
)

const maxMoney = 21_000_000 * 100_000_000

func total(values []int64) (int64, error) {
	var sum int64
	for _, v := range values {
		if v <= 0 || v > maxMoney || sum > math.MaxInt64-v {
			return 0, errors.New("an amount is out of range")
		}
		sum += v
	}
	if sum > maxMoney {
		return 0, errors.New("more than all the money that can ever exist")
	}
	return sum, nil
}

func main() {
	fmt.Println(total([]int64{50_000_000, 29_990_000}))
	fmt.Println(total([]int64{math.MaxInt64, 2}))
	var wrapped int64 = math.MaxInt64
	wrapped += 2
	fmt.Println("without the check:", wrapped)
}
```

It prints:

```text
79990000 <nil>
0 an amount is out of range
without the check: -9223372036854775807
```

## Real-life scenario

Musa runs the back office of a small exchange. A customer deposits 0.5 BTC from a coin of 0.8. The exchange's wallet receives one new coin of 0.5. Later, the exchange pays three withdrawals at once from five of its coins, in one transaction with three outputs to customers and one change output back to itself.

*What if* the back office tracked withdrawals by transaction ID, in the days before SegWit, and a copy with another ID was mined? The software sees "not found", pays the customer again, and loses money on every such case. Software that checked "did the customer receive a coin of this amount from these inputs?" was safe.

*What if* the code checked the outputs one by one and forgot the sum? An attacker makes one transaction with two outputs that together are more than the inputs. Each output alone looks fine. *Money is created from nothing.* The rule is about the **total**, and it must be checked with whole numbers that cannot overflow.

*What if* a transaction spends a coin and the same block contains a second transaction that spends it again? Each looks fine against the UTXO set as it was before the block. A node must update the set **as it goes**, transaction by transaction, so that the second one finds the coin already gone. Your project has a block exactly like this.

## Common mistakes

- Thinking that Bitcoin stores balances. It stores coins; balances are sums.
- Forgetting the change output, and giving the rest of the coin to the miner as a giant fee. This has happened to real people, with fees of thousands of dollars.
- Checking the signature and not the owner (or the other way round).
- Letting the reward of a block be spent before it matures.
- Computing amounts with floats, or adding without checking for overflow.
- Treating the transaction ID as final before it is in a block.

## Check yourself

1. Ada has three coins: 0.2, 0.05 and 0.6. She pays 0.7 with a fee of 0.0002. Which coins does she use, and what are the outputs?
2. Why can a coinbase coin not be spent at once?
3. A signature covers "this transaction". Why does that stop someone from redirecting the payment?
4. What was transaction malleability, and how did SegWit remove it?
5. Why must a node update its UTXO set after each transaction inside a block, and not only after the whole block?

## Sources

Composed from the Bitcoin paper (sections 2, 6 and 9), *Mastering Bitcoin* (chapters on transactions), *Programming Bitcoin* by Jimmy Song, MIT MAS.S62 lectures 4 (*Transactions and the UTXO model*) and 12 (*Transaction Malleability and Segregated Witness*), BIP 141, the page on UTXOs at Learn Me a Bitcoin, and Decker and Wattenhofer, *Bitcoin Transaction Malleability and MtGox* (2014). The subsidy schedule is Bitcoin's own consensus rule.
