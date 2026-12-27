# E06. Twenty certificates before lunch

**Scenario.** A hotel in Makurdi has twenty applicants for one job, and every one has a certificate. The manager has until lunch. Some of the twenty are real. Some were changed at home. And three were made by "Cousin Sunday's Digital Services", with a real, valid, perfect signature. *It is only the wrong person's signature.*

**Task.** Write two functions:

1. `judge(cert, trusted)` returns `"genuine"`, `"edited"` or `"unknown signer"`. A certificate is a dictionary:

```text
{"id": "BSA-1", "pdf": b"…the file…", "sha256": "…", "key": "…", "signature": "…"}
```

`trusted` is a set of public keys that the manager got **from the academy's website**. Ask in this order: Is the key trusted? If not: `"unknown signer"`. Does the signature fit `message(cert)`, and is `sha256` really the fingerprint of `pdf`? If one of them does not fit: `"edited"`.

2. `sort_all(certificates, trusted)` returns a dictionary with these three words as keys, always all three. Each value is the list of IDs, in the order in which they came.

`check` and `message` are finished for you.

**Hints.** The certificate carries its own key. This is practical, because the program knows which key to look for. But *carrying* a key is not the same as being *trusted*. Hex can also be written with capital letters, and it is still the same key.

**What if** you left out the check of `pdf` against `sha256`? Then the signature fits, everything is green, and the PDF can be a photo of a goat. Two links hold this chain: the signature protects the fingerprint, and the fingerprint protects the file. If you test only one, you have tested nothing.

**This is a piece of the project.** It is the heart of `verify`. There, two more questions follow: is it cancelled, and was the key good on that day?
