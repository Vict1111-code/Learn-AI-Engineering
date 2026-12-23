---
id: c03
title: Cryptography without mathematics
minutes: 60
---

## Concept

Cryptography solves a few very exact problems. Most mistakes happen because people take a tool for the *wrong* problem. So learn the tools by the question that each one answers:

| Tool | The question it answers | Is there a key? | Can you go back? |
| --- | --- | --- | --- |
| **Encoding** (Base64) | How do I write this with other characters? | no | yes, *everybody* can |
| **Hash** (SHA-256) | Is this still exactly the same? | no | no |
| **MAC** (HMAC) | Did someone *who knows our secret* make this? | one, shared | no |
| **Encryption** (AES, ChaCha20) | Who can read this? | one, shared | yes, with the key |
| **Signature** (Ed25519) | Did exactly *this person* make this? | a pair: one secret, one public | no |

Learn the first line by heart. **Encoding is not encryption.** `cGF0aWVudA==` looks secret. It is as secret as a text written in capital letters.

## Deep dive

**Encoding.** Anybody can undo it, with no key at all:

```python
import base64

hidden = base64.b64encode(b"password: four tired goats sing")
print(hidden)
print(base64.b64decode(hidden))
```

It prints:

```text
b'cGFzc3dvcmQ6IGZvdXIgdGlyZWQgZ29hdHMgc2luZw=='
b'password: four tired goats sing'
```

You will find passwords "protected" like this in real configuration files. Text that ends with `=` or `==` is worth a second look.

**Hash.** A hash turns anything, a word or a film, into a fingerprint of fixed length. The same input always gives the same fingerprint. Change one letter, and everything changes:

```python
import hashlib

for text in ["Dose: 10 mg", "Dose: 10 mg", "Dose: 70 mg"]:
    print(text, hashlib.sha256(text.encode()).hexdigest()[:32], "...")

a = int(hashlib.sha256(b"Dose: 10 mg").hexdigest(), 16)
b = int(hashlib.sha256(b"Dose: 70 mg").hexdigest(), 16)
print("bits that changed:", (a ^ b).bit_count(), "of 256")
```

It prints:

```text
Dose: 10 mg 4264424ec45b904c15c140d017e3b92f ...
Dose: 10 mg 4264424ec45b904c15c140d017e3b92f ...
Dose: 70 mg f2b8d4e0567de7c5bcda958606fc64c9 ...
bits that changed: 135 of 256
```

About half of all bits change, as if you had thrown 256 coins. So nobody can move "a little closer" to a wanted hash. This is what makes hashes useful for evidence: write down the hash on the first day, and in court you can show that the file is still the same.

*Old hashes are broken.* For MD5 and SHA-1, people can produce two different files with the same fingerprint. Use SHA-256.

**But a hash has no key.** An attacker who changes the file can also calculate the new hash and replace the old one. A hash next to the file protects against accidents. Against people, keep the hash somewhere else, or use a key.

**MAC: a hash with a secret.** Only someone who knows the key can make it, and only someone who knows the key can check it. Your Flask cookie works like this.

```python
import hashlib, hmac

key = b"a long random secret that both sides know"
message = b"pay 100 to Ada"
tag = hmac.new(key, message, hashlib.sha256).hexdigest()

def genuine(message, tag):
    expected = hmac.new(key, message, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, tag)

print(genuine(b"pay 100 to Ada", tag), genuine(b"pay 900 to Ada", tag))
```

It prints:

```text
True False
```

`compare_digest` compares in constant time. A normal `==` stops at the first wrong letter, and is a tiny bit faster if more letters are right. With thousands of measurements, that can be enough to guess the tag letter by letter.

**Encryption with one key.** The same key locks and opens. Use a finished recipe, such as `Fernet` from the `cryptography` package. It chooses safe settings for you, and it also adds a MAC, so nobody can change the secret text without being noticed:

```python
from cryptography.fernet import Fernet, InvalidToken

key = Fernet.generate_key()
box = Fernet(key)

secret = box.encrypt(b"Bed 4 is afraid of needles")
print(b"needles" in secret, len(secret))
print(box.decrypt(secret).decode())
print("the same text twice, the same result?", box.encrypt(b"hello") == box.encrypt(b"hello"))

try:
    Fernet(Fernet.generate_key()).decrypt(secret)
except InvalidToken:
    print("wrong key: nothing at all")
```

It prints:

```text
False 120
Bed 4 is afraid of needles
the same text twice, the same result? False
wrong key: nothing at all
```

The third line is important. The same text gives a different result each time, because something random is mixed in. Otherwise an observer would see "he sent the same message again", and that is already information.

**The key is now the problem.** You had a secret file, and now you have a secret key. This is progress only if the key is easier to protect. *A key that lies next to the locked file is a door with the key in the lock.* Where to keep it: not in the code, not in Git, not on the same USB disk. And somebody must have a second copy. If the key is lost, the data is lost, for ever. There is no "forgot password".

**Two keys: public and private.** With one shared key, how do you give it to a person on the other side of the world? The solution from the 1970s still feels like magic: a *pair* of keys that belong together. One you publish. One you never show anybody.

- Someone locks with your **public** key, and only your **private** key opens it.
- You sign with your **private** key, and everybody can check it with your **public** key.

```python
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

private = Ed25519PrivateKey.generate()
public = private.public_key()

letter = b"I allow Ada to test notes.example from 4 to 8 January."
signature = private.sign(letter)

for text in [letter, letter.replace(b"8", b"28")]:
    try:
        public.verify(signature, text)
        print("genuine:", text.decode())
    except InvalidSignature:
        print("CHANGED:", text.decode())
```

It prints:

```text
genuine: I allow Ada to test notes.example from 4 to 8 January.
CHANGED: I allow Ada to test notes.example from 4 to 28 January.
```

This is how HTTPS, app updates, and `git` over SSH know who is speaking. HTTPS uses all of these tools together: signatures to prove who the server is, public keys to agree on a fresh secret, and then fast encryption with one key.

**The three rules.**

1. **Never invent your own.** You will make something that *you* cannot break. That proves nothing.
2. **Use the finished recipe of a well-known library.** The dangerous parts of `cryptography` are in a module that is really named `hazmat`, "dangerous materials". We used one simple function from it. More than that is for experts.
3. **Randomness comes from `secrets`, never from `random`.** `random` is made for games. After some outputs, its next ones can be calculated.

## Technical example

Which tool for a stolen password table? Compare how much work a thief has. We do not measure time here. We count the steps:

```python
import hashlib

common = ["123456", "password", "clinic2027", "four tired goats sing"]

plain_hashes = {"ngozi": hashlib.sha256(b"clinic2027").hexdigest(), "chuka": hashlib.sha256(b"clinic2027").hexdigest()}
table = {hashlib.sha256(p.encode()).hexdigest(): p for p in common}          # calculated once, for everybody in the world
print("without salt:", {name: table.get(h) for name, h in plain_hashes.items()})

salts = {"ngozi": b"x81k", "chuka": b"p02z"}
salted = {name: hashlib.sha256(salts[name] + b"clinic2027").hexdigest() for name in salts}
print("with salt:   ", {name: table.get(h) for name, h in salted.items()})
print("the two stored values are equal:", salted["ngozi"] == salted["chuka"])

per_second = 10_000_000_000                                                  # a strong computer, SHA-256
print("SHA-256, all passwords of 8 small letters:", round(26**8 / per_second), "seconds")
print("scrypt, at 100 guesses per second:        ", round(26**8 / 100 / 3600 / 24 / 365), "years")
```

It prints:

```text
without salt: {'ngozi': 'clinic2027', 'chuka': 'clinic2027'}
with salt:    {'ngozi': None, 'chuka': None}
the two stored values are equal: False
SHA-256, all passwords of 8 small letters: 21 seconds
scrypt, at 100 guesses per second:         66 years
```

The salt makes the thief start again for each person. The slow hash makes every single guess expensive. You need *both*, and `generate_password_hash` from the last module gives you both. (The two speeds are examples. Real ones depend on the machine and the settings.)

*What if the password is `clinic2027`?* Then it is among the first million guesses, and even scrypt gives you only a few hours. Cryptography protects good passwords. It cannot save bad ones.

## Real-life scenario

A tax adviser wants to send documents safely. He puts them into a ZIP file with a password, and sends it by email. Two minutes later, he sends a second email: "The password is Taxes2027."

*What did he protect?* Nothing. Whoever can read the first email can read the second.

*What if he had told the password by telephone?* Much better. The attacker would need the mailbox *and* the telephone. The key must take a different way than the lock.

*What if he had used a shared folder with a login for each client?* Better still. There is no password to send, he can see who opened it, and he can take the access away.

One year later, he changes his computer. The old backups are encrypted, as they should be. The key was in a file on the old computer. "The data is completely safe now," says his nephew. "Even from you."

*What if* he had printed the key and put it into the safe? Then the story would be boring. Good security is usually boring.

## Common mistakes

- Calling Base64 "encrypted".
- Encrypting passwords. They must be hashed, because *nobody* should be able to get them back, not even you.
- SHA-256 alone for passwords. It is far too fast.
- The key next to the data.
- No second copy of the key.
- Using `random` for a token, a password or a key.
- "We use military-grade encryption." The question is always: who has the key?

## Check yourself

1. Which tool for each: a backup on a USB disk, a password table, a downloaded program, a link that must not be changed?
2. The hash of a file is written on the same website as the file. What does it prove, and what not?
3. Why must the same text not give the same encrypted result twice?
4. Explain public and private key to a child, with open padlocks.
5. Somebody says: "We cannot tell you your password, but we can email it to you." What do you now know about this website?

## Sources

Composed from the Python documentation (`hashlib`, `hmac`, `secrets`, `base64`), the documentation of the `cryptography` package, the OWASP cheat sheets on cryptographic storage and password storage, Computerphile's *Hashing Algorithms and Security*, and Crash Course Computer Science on cryptography.
