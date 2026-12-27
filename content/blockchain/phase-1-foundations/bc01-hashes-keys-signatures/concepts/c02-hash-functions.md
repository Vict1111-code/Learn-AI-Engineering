---
id: c02
title: Hash functions
minutes: 60
---

## Concept

A **hash function** reads any amount of data and gives back a short result that always has the same size. The one that you use here is SHA-256. Give it one word or a whole film: you get 32 bytes. Think of a fingerprint. It is small, it is easy to compare, and it tells you nothing about the person's face.

Four things make it useful:

| Property | In plain words |
| --- | --- |
| **Always the same** | The same data gives the same hash, on every computer, forever. |
| **One way** | From the hash, nobody can calculate the data. |
| **Wild** | Change one letter, and about half of all bits change. Similar data does not give similar hashes. |
| **No twins** | Nobody has ever found two different texts with the same SHA-256. |

With only this tool, you can already do something great: keep the hashes of a thousand files on one page, and notice if even one comma in one of them changes. A blockchain is, to a large part, this idea used again and again. Every block contains the hash of the block before it. So nobody can change an old one quietly. You will build this in module 2.

## Deep dive

**There must be twins.** There are endless many files, but only 2²⁵⁶ hashes. So somewhere, two files share one. The protection is that nobody can *find* them: the best known way needs about 2¹²⁸ attempts. All the Bitcoin mining machines in the world together do almost nothing but hashing, and even they would need billions of years. *"Impossible" in cryptography usually means "you do not have enough time, and neither does the sun".*

**Old functions die.** For MD5 and SHA-1, people have really made twins: two PDF files, different to the eye, with one hash. The website *SHAttered* in the resources lets you download such a pair. So these two have no place in new security code, even if you see them in old projects.

**One way, but not blind.** Here is the trap that catches good developers. A company wants to protect its customers and stores only the *hash* of every phone number. Is the number safe? No! There are only about a billion possible numbers for a country's mobile phones. An attacker hashes all of them and looks for the same result. This takes minutes. A hash protects a secret only if the secret is **hard to guess**. For passwords, there are special functions which are slow on purpose, such as Argon2 and scrypt.

**What a hash does not say.** It says: *these two are the same* or *these two are different*. It never says who made something, when, or if it is true. If a forger makes a false certificate and publishes its hash on a false website, everything fits perfectly. You need a signature for "who". That is lesson 4.

**Fields need borders.** If you hash a name and a course joined together, `"Ada" + "Web"` and `"Ad" + "aWeb"` are the same text and have the same hash. Put a border between them that cannot appear inside, such as a line break, and refuse line breaks in the fields.

## Technical example

One student wants 73 instead of 72:

```python
import hashlib

a = hashlib.sha256(b"Pass: Ada Obi, 72").digest()
b = hashlib.sha256(b"Pass: Ada Obi, 73").digest()
print(a.hex())
print(b.hex())
changed = sum((x ^ y).bit_count() for x, y in zip(a, b))
print(changed, "of 256 bits are different")

print(hashlib.sha256(("Ada" + "Web").encode()).digest() == hashlib.sha256(("Ad" + "aWeb").encode()).digest())
```

It prints:

```text
b473d4322948708be968e9bfad0becb50d70aa6c16e8227a1ee08019f8c95aab
d115bbfc614f34434560e2c4527323b9d287d04cc604b1bc2f12d7e6057c470b
138 of 256 bits are different
True
```

About half of the bits, as if somebody had thrown 256 coins. And the last line is the missing border.

Now the phone number. The "protected" number is in a public list, and we know only that it begins with 0803555:

```python
import hashlib

public_list = {hashlib.sha256(b"08035551907").hexdigest(): "a very private customer"}

for n in range(10_000):
    number = f"0803555{n:04}"
    h = hashlib.sha256(number.encode()).hexdigest()
    if h in public_list:
        print("found after", n + 1, "attempts:", number, "is", public_list[h])
```

It prints:

```text
found after 1908 attempts: 08035551907 is a very private customer
```

In Go, a big file goes through the hash function in small pieces. `io.Copy` does this for you, so a file of 8 GB needs almost no memory:

```go
package main

import (
	"crypto/sha256"
	"fmt"
	"io"
	"strings"
)

func main() {
	file := strings.NewReader("Pass: Ada Obi, 72") // in the project: os.Open("ada.pdf")
	h := sha256.New()
	if _, err := io.Copy(h, file); err != nil {
		fmt.Println(err)
		return
	}
	fmt.Printf("%x\n", h.Sum(nil))
}
```

It prints:

```text
b473d4322948708be968e9bfad0becb50d70aa6c16e8227a1ee08019f8c95aab
```

It is the same hash as in Python, two examples above. This is the point of it: two programs that have never met agree on 64 characters.

## Real-life scenario

In Kenya, an employer can today compare a school certificate with a fingerprint that the examinations council has put on a public blockchain. Now imagine a small academy that does the same with a simple list on its website. An employer receives a PDF, hashes it, and looks into the list. A changed grade gives another hash. The forgery is found in a second, and nobody has to call anybody.

*What if* the graduate opens the real PDF, looks at it, and presses "save"? Some programs write a new date into the file, where nobody can see it. The hash changes, although every word is the same. And your program says to an honest young man: **FORGED**. So a good checker says something else: *"This is not the file that was signed. Please ask for the original PDF."* It is just as strict, and it does not call anybody a criminal.

*What if* the list also contains the names, because this is practical? Then everybody on Earth can read who failed Networking in 2024. The fingerprint and an ID are enough.

*What if* you publish the hash of "name, course, grade" without the PDF, and think that nobody can read it? There are five grades. A curious neighbour tries all five. *The phone number again, in a nicer dress.*

## Common mistakes

- "We encrypted it with SHA-256." No. Encryption can be undone with a key. A hash cannot be undone at all.
- Hashing something that is easy to guess, and calling it private.
- Joining fields without a border.
- Using MD5 or SHA-1 in new code, because an old example on the internet does.
- Reading a huge file into the memory in one bite.
- Believing that a hash proves who made the file.

## Check yourself

1. Two files have the same SHA-256. What do you conclude?
2. You publish the hash of a phone number. Is the number private? Why?
3. The hash of a program is on the same website as the program. The website is attacked. What is the hash worth now?
4. How would you hash a name, a course and a grade so that no two students can ever have the same text?
5. Say in one sentence what a hash proves, and in one sentence what it does not.

## Sources

Composed from the standard FIPS 180-4 (NIST), Nakov's *Practical Cryptography for Developers*, the research website SHAttered, Computerphile's *Hashing Algorithms and Security*, Anders Brownworth's *Blockchain 101*, the OWASP cheat sheet on password storage, and the documentation of `hashlib` and `crypto/sha256`. The report about Kenya is from Technext, August 2026.
