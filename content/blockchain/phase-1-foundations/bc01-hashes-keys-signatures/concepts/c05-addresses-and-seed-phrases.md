---
id: c05
title: Addresses and seed phrases
minutes: 65
---

## Concept

You now have a private key and a public key. People who use a wallet never see either of them. They see two other things:

- An **address**, such as `0xf39F…2266`. It is a short name for a public key. You can give it to everybody, as you give people the number of your bank account.
- A **seed phrase**: 12 or 24 ordinary English words, such as "river goat piano …". From these words, the wallet can calculate **every** private key that it will ever have.

So remember it like this: *the address is where the money goes in. The words **are** the money.* Whoever has the words has everything, today and in ten years, from any computer in the world. There is no "forgot my password", and no office that opens on Monday.

All of this is calculated, and in one direction only:

```text
random bits → words → seed → private key → public key → address
```

No step needs the internet. You can make an address on an island, under a palm tree. The blockchain learns about it only when the first money arrives.

## Deep dive

**From bits to words (BIP-39).** For 12 words, the wallet takes 128 random bits. It adds 4 check bits, which come from the SHA-256 of the first 128. This makes 132 bits, and 132 = 12 × 11. Eleven bits are a number from 0 to 2,047, and there is a fixed list with exactly 2,048 words. So every word is a number in a costume.

The check bits are the reason why a wallet can often say "these words are wrong" if you made a mistake. Often, not always: with 12 words, one wrong combination out of 16 passes by luck.

**From words to many keys.** The words are put through 2,048 rounds of a hash function. This gives the *seed*. From the seed, keys grow like branches on a tree, and each branch has a path. The first Ethereum account is usually at `m/44'/60'/0'/0/0`. So one phrase brings back all your accounts. And if a new wallet shows you an empty account for the right words, do not cry yet. Perhaps it only looks at another branch.

**From public key to address.** Ethereum takes the public key (64 bytes), hashes it with **Keccak-256**, and keeps the last 20 bytes. Be careful with the name. Keccak-256 is *almost* SHA3-256, but not quite: one byte at the end of the data is different, and so the results have nothing in common. Python's `hashlib.sha3_256` gives you a beautiful address that belongs to nobody. Money that is sent there is gone.

**The capital letters** in an address are not decoration. They are a small check against typing mistakes (EIP-55). You build it in exercise 7.

**Is a short name dangerous?** The address has 160 bits, so nobody finds a second key for a *whole* address. But a wallet shows only the beginning and the end. To find a key whose address has the same first four and last four signs takes about four billion attempts. For a fast computer, this is a coffee break. Remember this number when you read the story below.

## Technical example

From random bits to word numbers. To see something, we use 16 bytes that are certainly not random:

```python
import hashlib

def word_numbers(random_bytes):
    bits = "".join(f"{b:08b}" for b in random_bytes)
    check = f"{hashlib.sha256(random_bytes).digest()[0]:08b}"[:len(bits) // 32]     # 4 bits for 128
    bits += check
    return [int(bits[i:i + 11], 2) for i in range(0, len(bits), 11)]

print(word_numbers(bytes(16)))
print(len(word_numbers(bytes(32))), "words for 256 bits")
```

It prints:

```text
[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3]
24 words for 256 bits
```

Number 0 in the official list is "abandon", and number 3 is "about". So this is the phrase "abandon abandon abandon … about". It is the most famous phrase in the world, and it is in every test of every wallet. *There are programs that watch its accounts day and night. If you send one cent there, it is gone before you can breathe.*

Now from the words to the seed. The wallet does 2,048 rounds, so that trying many phrases is slow:

```python
import hmac

def seed(phrase, password=""):
    block = hmac.digest(phrase.encode(), b"mnemonic" + password.encode() + b"\x00\x00\x00\x01", "sha512")
    total = int.from_bytes(block, "big")
    for _ in range(2047):
        block = hmac.digest(phrase.encode(), block, "sha512")
        total ^= int.from_bytes(block, "big")
    return total.to_bytes(64, "big")

phrase = "abandon " * 11 + "about"
print(seed(phrase).hex()[:32], "...")
print(seed(phrase, "TREZOR").hex()[:32], "...")
print(seed(phrase, "trezor").hex()[:32], "...")
```

It prints:

```text
5eb00bbddcf069084889a8ab91555681 ...
c55257c360c07c72029aebc1b53c05ed ...
f5057546039282b59dad6d6470999857 ...
```

The extra password is optional. The second line is a value from the official test list, so our seven lines are right. The third line shows a danger: *there is no wrong password.* Every password opens *some* wallet. With a typing mistake, it is a perfectly valid and perfectly empty one.

The rest of the way, down to the finished address, is the last of the worked examples.

In Go, with the library that Ethereum itself uses, the end of the way is three lines. This needs `go get github.com/ethereum/go-ethereum`, so do it on your own computer:

```go
// Needs the package go-ethereum. The key is the first public test key of the tool Foundry. Never send money to it.
key, err := crypto.HexToECDSA("ac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80")
if err != nil {
	log.Fatal(err)
}
public := crypto.FromECDSAPub(&key.PublicKey)        // 04, then x, then y: 65 bytes
hash := crypto.Keccak256(public[1:])                 // without the 04
fmt.Println(hex.EncodeToString(hash[12:]))           // f39fd6e51aad88f6f4ce6ab8827279cfffb92266
fmt.Println(crypto.PubkeyToAddress(key.PublicKey))   // 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
```

## Real-life scenario

Every Friday, Ngozi pays her supplier. Nobody types 40 signs, so she opens her history, copies the address from last week, and sends. She even checks it: it begins with `f39F` and ends with `2266`. Good.

On Thursday, a thief has let his computer run for a coffee break. He has found a key whose address also begins with `f39F` and ends with `2266`. Then he has sent her a payment of nothing. Now his address is in her history, on top. On Friday, Ngozi copies the wrong line. She *checks* it. It fits.

This is called **address poisoning**. The security company Hacken reports one such theft at the beginning of 2026 that was worth 24 million dollars.

*What if* she compares a few signs in the middle too? Better, but tired people do not do this every Friday for five years. A saved contact list is the real answer: check the address *once*, on the telephone, with a voice that you know, and then never copy again.

*What if* somebody from "wallet support" writes to her, very friendly, and asks for the 12 words "to repair her account"? Nobody who is honest will ever need these words. **Not the support, not the police, not the bank, and not your cousin who is good with computers.** The only place for them is the wallet itself, on the day when you restore it.

*What if* she takes a photo of the words, so that she never loses them? The phone sends the photo to the cloud. Now the money is protected by the password of her email. It is "ngozi123".

## Common mistakes

- Typing the words into a website, a form or a chat. For any reason.
- Inventing your own 12 words. People are not random. "I love my mother" is taken.
- Comparing only the beginning and the end of an address.
- `sha3_256` instead of Keccak-256. No error, only a wrong address.
- Leaving the byte `04` in front of the public key when you hash it. The same silence.
- One phrase for tests and for real money.

## Check yourself

1. Why do 2,048 words fit exactly to 11 bits?
2. Somebody knows your address. What can they see, and what can they do?
3. You type your words into a new wallet, and it is empty. Name two possible reasons that are not a theft.
4. Why does a wallet notice most typing mistakes in the words, but not all?
5. Your aunt wants to write her words on paper and put it "somewhere safe". What do you ask her?

## Sources

Composed from the standards BIP-39 and EIP-55, *Mastering Ethereum* (keys and addresses), *Mastering Bitcoin*, chapter 4, the ethereum.org page on accounts, Whiteboard Crypto's *BIP39 Explained*, and Hacken's security report for the first quarter of 2026. The test values are from the official list for BIP-39.
