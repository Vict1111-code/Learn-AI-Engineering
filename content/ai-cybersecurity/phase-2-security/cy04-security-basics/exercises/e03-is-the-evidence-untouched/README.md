# E03. Is the evidence untouched?

**Scenario.** On the first day of a case, you copied the files and wrote down their fingerprints with the command `sha256sum *`. Its output is a small text with one line for each file. Today, somebody asks whether everything is still the same.

```text
f2ca1bb6c7e907d06dafe4687e579fce76b37e4e93b7605022da52e6ccc26fd2  auth.log
5891b5b522d5df086d0ff0b110fbd9d21bb4fc7163af34d08286a2e846f6be03  photo of the desk.jpg
```

**Task.** Write `check(files, receipt)`.

- `files` is a dictionary: the name, and the content as `bytes`.
- `receipt` is the text from the first day: 64 hexadecimal characters, then a space, then a space or a `*`, then the name. (The star means "read as binary". `sha256sum` writes it on some systems.)

Return a dictionary with four **sorted** lists of names:

| Key | Means |
| --- | --- |
| `"same"` | in both, and the fingerprint fits |
| `"changed"` | in both, and the fingerprint does not fit |
| `"missing"` | on the receipt, but not here any more |
| `"extra"` | here, but not on the receipt |

- Capital letters in a fingerprint are fine. Names can contain spaces. Empty lines are ignored.
- Any other line that does not fit the pattern raises a `ValueError`. A damaged receipt is news, not a detail.

**Hints.** `hashlib.sha256(content).hexdigest()`. Take a line apart with slices: `line[:64]`, `line[64:66]`, `line[66:]`. Use `splitlines()`. Check the 64 characters with `all(c in "0123456789abcdef" for c in ...)`. Do not use `split()` on the whole line, because of names with spaces.

**What if** you reported only the changed files? An attacker who *deletes* the interesting log would not appear at all. And a new file in the evidence folder is also a question: who put it there?

**This is a piece of the project.** You will hand in scan files together with a receipt. The self-check does exactly what you write here.
