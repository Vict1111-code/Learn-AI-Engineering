---
id: c04
title: Digital signatures
minutes: 70
---

## Concept

A **digital signature** answers two questions at the same time: *who* approved this, and has it *changed* since?

- To **sign**, you need the private key and the message. You get 64 bytes.
- To **check**, you need the public key, the message and the 64 bytes. You get yes or no.

A signature on paper always looks the same. This is its weakness: you can copy it with a phone. A digital signature is calculated **from the message**. Put it on another message, and it is wrong. It fits exactly one text, like a shoe that fits exactly one foot in the whole world.

Every payment on a blockchain is such a message: "I, this key, send this much to that address." The network has no password and no account manager. It checks the signature, and that is all it checks. So a signature on a blockchain is not *about* the money. It **is** the money.

## Deep dive

**Sign a fingerprint.** We usually do not sign the whole PDF, but a short record that contains its hash. Then a letter and a film take the same time. This makes a chain with two links: *the signature protects the hash, and the hash protects the file.* A checker must test both.

**Two families.** You will meet these names everywhere:

| | Ed25519 | ECDSA on the Bitcoin curve |
| --- | --- | --- |
| Who uses it | Solana, SSH, many tools, your project | Bitcoin, normal Ethereum accounts |
| Size | 64 bytes | 64 bytes, and Ethereum adds a small `v` |
| How easy to use it wrongly | hard | easy |

The small `v` lets everybody calculate the signer's key from the signature itself. This is why an Ethereum payment does not need to say who sent it.

**The famous mistake.** ECDSA needs a fresh, secret number for every signature. It is called *k*, or the *nonce*. If you use the same *k* for two different messages, then everybody can calculate your private key from the two signatures, with school mathematics:

```text
k = (h1 − h2) / (s1 − s2)          private key = (s1 × k − h1) / r
```

Everything on the right side is public. Sony did this with the PlayStation 3: it used one fixed number for every signature, and in 2010 its private key was calculated in front of an audience. Today, good libraries calculate *k* from the message and the key (RFC 6979), so it cannot repeat. Ed25519 always works like this. You will steal a key yourself in the second example.

**A valid signature is not the truth.** It proves that this key signed these bytes. It does not prove that the content is true, that the signer read it, or that the signer was sober.

**Whose key?** Here most home-made systems fall. A forger sends you a PDF, a signature and a public key, and everything fits. Of course it does: it is *his* key. The key must come from a place that you already trust, and **never** from the thing that you are checking.

**Old messages come back.** A signature has no memory. "Pay Musa 50,000" is still valid tomorrow. So a good message contains a number that is used only once, an end date, and the name of the system for which it is meant. Ethereum does exactly this, with a counter for each account and a number for each chain. You use both in module 3.

## Technical example

```python
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

private = Ed25519PrivateKey.generate()
public = private.public_key()
message = b"certificate-v1\nBSA-2026-0114\nAda Obi\nWeb development\n"
signature = private.sign(message)
print(len(signature), "bytes")

def check(message, signature):
    try:
        public.verify(signature, message)          # gives back nothing if it is right
        return "right"
    except InvalidSignature:
        return "WRONG"

print("original:   ", check(message, signature))
print("other name: ", check(message.replace(b"Ada", b"Eve"), signature))
print("one bit:    ", check(message, bytes([signature[0] ^ 1]) + signature[1:]))
```

It prints:

```text
64 bytes
original:    right
other name:  WRONG
one bit:     WRONG
```

And now the famous mistake, with the real curve of Bitcoin. A treasurer signs two payments with the same *k*. After the comment in the middle, only public numbers are used:

```python
import hashlib

p = 2**256 - 2**32 - 977
n = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141          # the number of points
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)

def add(P, Q):
    if P is None or Q is None:
        return P or Q
    (x1, y1), (x2, y2) = P, Q
    if x1 == x2 and (y1 + y2) % p == 0:
        return None
    slope = 3 * x1 * x1 * pow(2 * y1, -1, p) if P == Q else (y2 - y1) * pow(x2 - x1, -1, p)
    x = (slope * slope - x1 - x2) % p
    return x, (slope * (x1 - x) - y1) % p

def times(k, P):                                   # double, and add what is needed
    result = None
    while k:
        if k & 1:
            result = add(result, P)
        P, k = add(P, P), k >> 1
    return result

def sign(message, secret, k):
    h = int.from_bytes(hashlib.sha256(message).digest(), "big")
    r = times(k, G)[0] % n
    return h, r, (h + r * secret) * pow(k, -1, n) % n

secret, k = 20261223, 424242                       # the mistake: one k for two messages
h1, r1, s1 = sign(b"Pay Musa 50,000", secret, k)
h2, r2, s2 = sign(b"Pay Ene 20,000", secret, k)

# ---- the thief sees only h, r and s ----
print("the same r, so the same k:", r1 == r2)
found_k = (h1 - h2) * pow(s1 - s2, -1, n) % n
found_secret = (s1 * found_k - h1) * pow(r1, -1, n) % n
print("the private key is", found_secret)
```

It prints:

```text
the same r, so the same k: True
the private key is 20261223
```

You have just calculated a private key. *Use a library for everything that is real, and never invent your own k.*

In Go, for the project. Note that `Verify` gives you `true` or `false`, and it is your job to look at it:

```go
package main

import (
	"crypto/ed25519"
	"fmt"
)

func main() {
	private := ed25519.NewKeyFromSeed(make([]byte, 32)) // all zeros: only for a lesson!
	public := private.Public().(ed25519.PublicKey)
	message := []byte("Ada Obi, Web development")
	signature := ed25519.Sign(private, message)
	fmt.Println(ed25519.Verify(public, message, signature))
	message[0] = 'I'
	fmt.Println(ed25519.Verify(public, message, signature))
}
```

It prints:

```text
true
false
```

## Real-life scenario

A savings group has a treasurer, Mama Rose, who approves payments with her key. On Friday she signs: "Pay Musa 50,000." The program checks the signature, and pays. Musa is happy.

On Saturday, Musa sends *the same message* again. The signature is perfect. Mama Rose did sign this. The program pays. On Sunday, Musa has bought a motorcycle. On Monday, he sends it a third time, because he also needs a helmet.

*What if* the message had said "Payment number 118: pay Musa 50,000, valid until 30 June, savings group Otukpo"? Then the second one is refused, because 118 is done. And another group cannot use it either.

*What if* Mama Rose gets a window with the text `0x095ea7b3000000…` and a button that says "Confirm"? She confirms, because lunch is ready. The mathematics is perfect, and the money is gone. Many thefts from wallets are exactly this. **Show people in plain words what they sign.** If you cannot, this is a mistake in your program, and not in Mama Rose.

*What if* the check gives "wrong", and the program writes it into a log and goes on? Then you have a very honest diary of how you were robbed.

## Common mistakes

- Trusting a public key that came together with the file.
- Testing the signature, but not the hash of the file. Or the other way round.
- `if key.verify(...)` in Python. It gives back nothing when all is well. The error is the answer.
- Signing without a number, an end date and a purpose.
- Going on after a wrong signature.
- Saying "the certificate is true" when you mean "the academy signed it".

## Check yourself

1. Why can nobody cut a signature out of one certificate and glue it onto another?
2. The signature is right, but the student has never been in the course. What went wrong? Can a program notice it?
3. Write down three things that you would add to "Pay Musa 50,000" before you sign it.
4. A website shows a file, its signature and the public key. The website was attacked last night. What can you still trust?
5. Two signatures from the same ECDSA key have the same `r`. What do you do in the next ten minutes, if it is your key?

## Sources

Composed from RFC 8032 (Ed25519), RFC 6979 (deterministic ECDSA), Boneh and Shoup's *A Graduate Course in Applied Cryptography*, Nakov's *Practical Cryptography for Developers*, Computerphile's *What are Digital Signatures?*, 3Blue1Brown's *But how does bitcoin actually work?*, and the documentation of `cryptography` and `crypto/ed25519`.
