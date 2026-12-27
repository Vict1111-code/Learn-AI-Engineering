---
id: c03
title: Public and private keys
minutes: 70
---

## Concept

Imagine a factory for padlocks with one master stamp. Everybody can look at a lock and see: yes, this is the mark of the factory. Only the factory can *make* the mark. A pair of keys works like this:

- The **private key** is a secret number. It makes the mark.
- The **public key** is for the whole world. It recognises the mark, and it can make nothing.

The public key is calculated from the private key. This calculation is easy in one direction and hopeless in the other. So you can print your public key on a T-shirt.

There is no office that gives you a key. You choose a random number, and it is yours. Nobody else will ever choose the same one, because there are about as many possible keys as there are atoms in the visible universe, give or take a few zeros. This is a strange kind of freedom: no form, no bank, no manager. *And also nobody who can help you if you lose it.*

## Deep dive

How can a calculation be easy in one direction only? You can see it with your own eyes, with school mathematics.

**The curve.** Bitcoin and Ethereum use the curve y² = x³ + 7. Its name is secp256k1. (Nobody can pronounce it. Say "the Bitcoin curve".) There is a rule that takes two points on this curve and gives a third one. We call it "adding", although it has little to do with 2 + 2. And there is one point where everybody starts, called **G**.

**The key.** Your private key is a number *k*. Your public key is the point that you reach if you add G to itself *k* times.

**The small world.** The real numbers have 77 digits. So we make the world small: every number goes round at 17, as the hours of a clock go round at 12. Check the first point by hand. For (15, 13): 13² = 169, and 169 on this clock is 16. On the other side, 15³ + 7 = 3,382, and this is also 16. It fits, so the point is on the curve.

**Why nobody can go back.** In the example below, look at steps 5 and 6: from (6, 6) to (5, 8). There is no pattern. If I give you the point (1, 5) and ask for the number, you must search the list until you find 10. This list has 17 points. On the real curve, it has about 2²⁵⁶, and even the best known trick needs about 2¹²⁸ steps.

**Why you can go forward.** Your computer does not take *k* steps either. It doubles: G, 2G, 4G, 8G, and so on, and then adds the ones that it needs. For the biggest key in the world, this takes a few hundred steps. **A few hundred steps against 2¹²⁸.** The whole trick, and all the money behind it, is in this difference.

**Randomness is the weak place.** The curve is strong. People are not. A key made from "benueskills2015" is found in an afternoon, because attackers try names, years and sentences first. A key must come from the secure random source of the operating system: `secrets` in Python, `crypto/rand` in Go. Never from `random` or `math/rand`. These are made for games, and their next number can be calculated.

**And quantum computers?** A large one could go back. Nobody has one today that can. There are already new standards for the time after, and the large blockchains are planning the change. What can you do now? Write the *name* of the method into your formats, as the first line `certificate-v1` does in the project. Then you can change it one day without breaking everything.

## Technical example

The small world, complete. Read `add` once, and do not worry if the formula feels like magic:

```python
p = 17
G = (15, 13)

def add(P, Q):
    if P is None or Q is None:                     # None is the "zero" of this world
        return P or Q
    (x1, y1), (x2, y2) = P, Q
    if x1 == x2 and (y1 + y2) % p == 0:
        return None
    if P == Q:
        slope = 3 * x1 * x1 * pow(2 * y1, -1, p)
    else:
        slope = (y2 - y1) * pow(x2 - x1, -1, p)
    x = (slope * slope - x1 - x2) % p
    return x, (slope * (x1 - x) - y1) % p

point, line = None, []
for k in range(1, 18):
    point = add(point, G)
    line.append(f"{k}:{point}")
print(*line)
print("18:", add(point, G) or "back to the start")
```

It prints:

```text
1:(15, 13) 2:(2, 10) 3:(8, 3) 4:(12, 1) 5:(6, 6) 6:(5, 8) 7:(10, 15) 8:(1, 12) 9:(3, 0) 10:(1, 5) 11:(10, 2) 12:(5, 9) 13:(6, 11) 14:(12, 16) 15:(8, 14) 16:(2, 7) 17:(15, 4)
18: back to the start
```

Now the real size, with a library that experts have tested. `cryptography` does the same as `add`, only faster, and without the mistakes that a home-made version always has:

```python
import secrets
from cryptography.hazmat.primitives.asymmetric import ec

one = ec.derive_private_key(1, ec.SECP256K1()).public_key().public_numbers()
print("k = 1 gives G itself:", hex(one.x)[:20], "...")

a = ec.derive_private_key(12345678901234567890, ec.SECP256K1()).public_key().public_numbers()
b = ec.derive_private_key(12345678901234567891, ec.SECP256K1()).public_key().public_numbers()
print("neighbours?", hex(a.x)[:20], "...", hex(b.x)[:20], "...")

mine, yours = secrets.token_bytes(32), secrets.token_bytes(32)
print("two real keys:", len(mine), "bytes each, the same:", mine == yours)
```

It prints:

```text
k = 1 gives G itself: 0x79be667ef9dcbbac55 ...
neighbours? 0x99c126da20397558f2 ... 0x420b29056e8aa6d684 ...
two real keys: 32 bytes each, the same: False
```

Two private keys that are neighbours give public keys that have nothing in common. The same in Go, with Ed25519, the kind of key that you use in the project:

```go
package main

import (
	"crypto/ed25519"
	"crypto/rand"
	"fmt"
)

func main() {
	public, private, err := ed25519.GenerateKey(rand.Reader)
	if err != nil {
		fmt.Println(err)
		return
	}
	fmt.Println(len(public), "bytes for the world,", len(private.Seed()), "bytes for nobody")
}
```

It prints:

```text
32 bytes for the world, 32 bytes for nobody
```

## Real-life scenario

An academy makes one key pair. The private key stays in the office. The public key goes on the website, on the letter paper, and on a sign next to the door. From now on, everybody can check its certificates, and nobody can make new ones from the sign.

*What if* the director wants a key that he can remember, and makes it from the name of the academy and the year? Then the first curious student who reads this lesson has it too.

*What if* he asks a website, "Please generate a private key for me"? The website is happy to help. It also keeps a copy. A key that somebody else has seen is not a private key. *The same is true if you ask an AI assistant.*

*What if* two people choose the same number by chance? Then they have the same key, and each can sign for the other. But this will not happen. It is much more probable that a cow falls through your roof while you read this sentence. Look up. You see?

## Common mistakes

- "The public key decrypts the signature." It does not. Nothing here is encrypted. It checks if an equation is right.
- Writing your own curve code for real money. The small version is for learning. For real work, use a tested library.
- Using `random` instead of `secrets`.
- Sending the private key "only for a test".
- Thinking that the public key must be hidden. It must be *right*, and that is something else: people must get it from a place that they trust.

## Check yourself

1. In the small world, which secret number gives the point (12, 16)?
2. Everybody knows G. Why does this not make the system weaker?
3. Why can your computer calculate the public key quickly, if *k* has 77 digits?
4. What is wrong with a private key made from a sentence out of a famous book?
5. Somebody gives you a public key on a piece of paper and says: "This is the academy's." What do you check?

## Sources

Composed from *Mastering Bitcoin* (Antonopoulos and Harding), chapter 4, Dan Boneh's course *Cryptography I*, Nakov's *Practical Cryptography for Developers*, Jimmy Song's *Programming Bitcoin*, Computerphile's *Elliptic Curves*, and the documentation of `cryptography` and `crypto/ed25519`.
