---
id: c01
title: Bytes and hexadecimal
minutes: 50
---

## Concept

A computer knows no names, no photos and no money. It knows **bytes**. A byte is a number from 0 to 255, and everything else is an agreement about what the numbers mean. The three bytes `65 100 97` are the word "Ada", if we agree to read them as text. A photo is some millions of such numbers. A private key is 32 of them, and this is why losing a key feels so unfair: it is only a small line of numbers, and it can be worth a house.

People are bad at comparing long rows of numbers. So programmers write bytes in **hexadecimal**, called *hex*. We usually count with ten signs. Hex counts with sixteen: `0` to `9`, and then `a` to `f`, where `a` is ten and `f` is fifteen. The beautiful part: **two hex signs are always exactly one byte**, from `00` to `ff`. So you can count bytes with your eyes:

| What | Bytes | Hex signs |
| --- | --- | --- |
| A byte | 1 | 2 |
| An Ethereum address | 20 | 40 |
| A private key, or a SHA-256 hash | 32 | 64 |
| A signature (Ed25519) | 64 | 128 |

If you see a text of 64 hex signs, be careful. It can be a harmless fingerprint. It can also be somebody's private key. *You cannot see the difference, and this is why nobody should ever paste one into a chat to ask.*

## Deep dive

**Do one by hand.** The letter A is the number 65. How often does 16 go into 65? Four times, and 1 is left over. So A is `41`. And back: 4 × 16 + 1 = 65. Do it with 200 now, on paper. (You should get `c8`.)

**The label.** In Ethereum, hex usually begins with `0x`. This is only a sign that says "what follows is hex". It is not part of the data. Many bugs come from a program that forgets to remove it, or removes it twice.

**Zeros at the front are important.** As a *number*, `0a` and `a` are the same. As *bytes*, `a` is only half a byte, and `000a` is two bytes. A key that begins with a zero byte is still 32 bytes long. A program that cuts the zero away works 255 times, and fails the 256th time. This is the worst kind of mistake, because every test was green.

**Which end comes first?** The bytes `d5 37` are 54,583 if the big part comes first (*big-endian*), as in our normal way of writing. If the small part comes first (*little-endian*), they are 14,293. Ethereum writes numbers with the big part first. Bitcoin stores many of its numbers the other way round. Both are fine. Mixing them is not.

**Money is a whole number.** A blockchain has no decimal point. The stablecoin USDC counts in millionths of a dollar, so one dollar is the number 1,000,000. The program that shows it to people puts the point in. Until then, it stays a whole number, because the computer's decimal numbers are a little bit wrong, as you will see now.

## Technical example

```python
print(list("Ada".encode()))                    # text to bytes, seen as numbers
print("Ada".encode().hex())                    # the same bytes in hex
print(bytes.fromhex("416461").decode())        # and back

print(int.from_bytes(bytes.fromhex("d537"), "big"))
print(int.from_bytes(bytes.fromhex("d537"), "little"))

amount = int("0x0f4240", 16)                   # from a real kind of message: a USDC payment
print(amount, "millionths, so", f"{amount // 10**6}.{amount % 10**6:06}", "dollars")
print(0.1 + 0.2)                               # this is why money is never a decimal number
```

It prints:

```text
[65, 100, 97]
416461
Ada
54583
14293
1000000 millionths, so 1.000000 dollars
0.30000000000000004
```

The last line is not a mistake in Python. Every computer does this, and three lines of code later it is somebody's missing cent.

The same work in Go, for the project. `big.Int` is there because the numbers of a blockchain often have 256 bits, and the normal numbers of Go end at 64:

```go
package main

import (
	"encoding/hex"
	"fmt"
	"math/big"
)

func main() {
	b := []byte("Ada")
	fmt.Println(b, hex.EncodeToString(b))

	n := new(big.Int).SetBytes([]byte{0xd5, 0x37})
	n.Add(n, big.NewInt(1))
	fmt.Printf("%x\n", n)

	_, err := hex.DecodeString("41646")
	fmt.Println(err)
}
```

It prints:

```text
[65 100 97] 416461
d538
encoding/hex: odd length hex string
```

Look at the last line. Half a byte is an *error*, and Go says so. Do not hide such errors. They are the cheapest warnings that you will ever get.

## Real-life scenario

Baba Tunde sells rice, and his nephew has built him a payment page for stablecoins. On the first day, a customer pays for one bag. The page reads the amount `0x0f4240`, turns it into 1,000,000, and shows in large green letters: **"1,000,000 DOLLARS RECEIVED"**.

Baba Tunde sits down. He calls his wife. He calls the pastor. He tells the customer to take all the rice, and the shelves too. Then the nephew comes home and says a small word: *decimals*. It was one dollar.

*What if* the mistake had gone the other way? Then the page would divide twice, show 0.000001 dollars, and tell an honest customer that he has paid nothing. That is less funny, because now there is a fight in the shop.

*What if* the nephew stores the amount as 1.0, a decimal number? It works, until he adds up ten thousand payments and the sum is not what the bank says. The rule: **store the raw whole number, and make it beautiful only at the moment when a person looks at it.**

*What if* the next coin has 18 decimals, and not 6? Ether does. So the number of decimals is something that you look up for every coin. You never guess it, and you never write it once for all.

## Common mistakes

- Hashing the text `"416461"` (six bytes) when you meant the three bytes that it stands for. Decode first.
- Losing a zero at the front, because a key or an address was treated as a number.
- Comparing `0xAB` and `0xab` as text. They are the same byte. Compare bytes.
- Using `float` for money. It rounds, silently.
- Believing that hex hides something. Everybody can read it. It is a way of writing, not a lock.

## Check yourself

1. How many hex signs does an address of 20 bytes need, without `0x`?
2. What is `ff` + 1 in hex, and how many bytes does it take?
3. A message says that you received `0x05f5e100` of a coin with 6 decimals. How many whole coins is that?
4. Why does a program that cuts zeros away fail only once in 256 times, and why is this worse than failing always?
5. A colleague sends you a text of 64 hex signs and asks: "What is this?" What do you answer, before you look at it any longer?

## Sources

Composed from Svetlin Nakov's *Practical Cryptography for Developers*, the Python documentation (`bytes`, `int`), the Go documentation (`encoding/hex`, `math/big`), and the ethereum.org documentation on how data is encoded.
