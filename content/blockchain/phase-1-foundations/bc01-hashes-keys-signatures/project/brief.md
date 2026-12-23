# Project 1: The certificate checker

## The real problem

In September 2026, Nigeria's Minister of Education said that the ministry and the National Youth Service Corps are working on a direct link between their systems, so that forged certificates are noticed. Since June 2026, the Corps has asked for a certificate from the national database NERD. Kenya went another way: its examinations council puts the fingerprints of more than 15 million school records on a public blockchain, and an employer can compare.

Both are large systems for whole countries. But who helps the small training academy down the road, whose certificates are a PDF with a nice border? Today, an employer calls. Nobody answers. The employer believes the paper, or does not believe an honest student. Both are bad.

You build the small, honest version: signed certificates that anybody can check **without the internet and without calling anybody**. The new digital certificates of the world work on the same idea. The W3C standard for them (*Verifiable Credentials 2.0*, from May 2025) is linked in the resources. In a later module, you put one part of this on a blockchain, and you will know exactly why it belongs there and the rest does not.

## The situation

**Benue Skills Academy** in Makurdi teaches web development, networking and data analysis. (The academy, its students and its keys are invented.) Mrs. Agbo runs the office. This is what has happened so far:

- **2024.** The first key. It was used until 31 December and then ended, as planned.
- **2025.** The second key was on a laptop. The laptop was stolen in June. Now the thief can sign whatever he wants, with any date that he likes.
- **July 2026.** The third key is in use. A student changed his own PDF from C to A. And one certificate was cancelled, because the exam had been taken by a cousin.

Mrs. Agbo asks for a tool that gives one clear answer to an employer who has never heard the word "cryptography".

## Where to build it

On your own computer, in a new GitHub repository. **Go** is the language of this course, and its standard library has everything that you need. If you do not know Go yet, take two evenings for the [Tour of Go](https://go.dev/tour/) first: basics, structs, and errors are enough. You may use Python instead, with the package `cryptography`. The self-check accepts both. But from module 2, you will need Go.

Put `self_check.py` and `test_data.json` into the repository. Then make the samples, so that you can look at everything with your own eyes:

```bash
python self_check.py --samples
```

## What you build

```text
certcheck/
  go.mod, main.go, main_test.go      (or certcheck.py and test_certcheck.py)
  README.md            how to use it, what it proves, what it does not prove
  key-plan.md          where the key is, who may use it, what happens when it is lost
  .gitignore           contains *.key
  self_check.py, test_data.json, self_check.txt
```

One program with three commands:

```text
certcheck keygen KEYFILE
certcheck sign KEYFILE PDF ID NAME COURSE DATE
certcheck verify PDF SIGFILE REGISTRY
```

### Part 1. Agree on the bytes

A signature protects bytes, not meanings. So the first thing is an agreement, and every checker in the world must follow it exactly. A certificate is **six lines** in UTF-8. Every line, also the last one, ends with one line break (`\n`, never `\r\n`):

```text
certificate-v1
BSA-2026-0114
Ada Obi
Web development
2026-07-31
(the SHA-256 of the PDF, 64 small hex characters)
```

Refuse to sign, with a sentence, if:

- the ID is not 1 to 40 letters, digits and hyphens,
- the name or the course is empty, has spaces at an end, or contains anything that cannot be printed, such as a line break,
- the date is not a real date in the form `2026-07-31`.

*Why so strict?* You show it yourself in exercise 4: without these rules, two different certificates can have the same bytes.

### Part 2. `keygen`

Makes an Ed25519 key. Writes the 32-byte seed as 64 hex characters into the file, and prints the **public** key as 64 hex characters, and nothing else. Only the owner can read the file. If the file exists, the program refuses, and nothing is changed.

### Part 3. `sign`

Writes `PDF.sig.json` next to the PDF:

```text
{"id": …, "name": …, "course": …, "issued": …, "sha256": …, "key": …, "signature": …}
```

`key` is the public key and `signature` is the Ed25519 signature of the six lines, both in hex. (With Go: the seed becomes a key with `ed25519.NewKeyFromSeed`.)

### Part 4. `verify`

The registry is a file that the academy publishes on its website. Look at `samples/registry.json`:

- `keys`: every public key that the academy has ever had, with `from`, `until` (empty: no end) and `status` (`active`, `ended`, `stolen`),
- `issued`: for every ID, the fingerprint of the PDF. No names. The world does not need to know who failed Networking,
- `cancelled`: IDs that are no longer valid.

The first line of the answer is one of four words. The second line is one sentence for a person. For a genuine certificate, it shows the name, the course and the date.

| Word | When |
| --- | --- |
| `UNKNOWN SIGNER` | The key is not on the list. Or the key was not in use on that date. Or the key was **stolen**, and this ID with this fingerprint is not in `issued`. |
| `EDITED` | The signature does not fit the six lines, or the PDF is not the file that was signed. |
| `CANCELLED` | Everything fits, but the academy has cancelled this ID. |
| `GENUINE` | None of the above. |

The order of your questions decides what the employer reads. Is the key on the list? Is anything changed? Is it cancelled? Was the key good? A changed file with a cancelled ID is `EDITED`, because you cannot trust its ID at all.

The exit code is 0 for `GENUINE`, 1 for the other three, and 2 if the program could not check (a missing file, a damaged file). *"I could not check" is not "it is false".* A person's job may depend on this difference.

### Part 5. Your own tests

At least ten. Take a good certificate and change **one character** of the PDF, the signature, the key, the name and the date, one after another. Each must be noticed. Then the keys: last day, day after, stolen and listed, stolen and not listed.

### Part 6. Two pages for people

- **README.md**, with the headings *How to use it*, *What it proves*, and *What it does not prove*. Does "genuine" mean that Ada is good at web development? That the person in front of you *is* Ada? That the date is true? Where must the employer get the registry from, and what happens if it comes from the student?
- **key-plan.md**, one page for Mrs. Agbo: where the key is, who may use it, where the second copy is and when it was last tested, and what she does **in the first hour** after a laptop is stolen, step by step.

## Before you submit

```bash
python self_check.py
```

It builds your program, tries 21 certificates and ten kinds of nonsense, and writes `self_check.txt`. It tells you *what* is wrong, not the answer. When everything passes, commit the file too. Then give the program to somebody who does not write code, with one genuine and one false certificate, and say nothing. Every question that they ask is a sentence that is missing.

## A plan for the work (18 hours)

| Hours | What |
| --- | --- |
| 2 | Repository, `.gitignore` **before** the first key, `--samples`, read the registry |
| 2 | The six lines, with tests |
| 2 | `keygen` |
| 2 | `sign`, until section 2 of the self-check passes |
| 4 | `verify`: first a genuine one, then one more question at a time |
| 2 | Wrong input and good sentences |
| 2 | Your own tests |
| 2 | README, key plan, and the test with a real person |

## Out of scope

A website, a QR code, a database, a blockchain, a password on the key file. All of them are good ideas, and most of them come later. A small tool that is right is worth more than a big one that is nearly right.
