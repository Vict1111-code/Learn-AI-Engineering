# E02. Fingerprint a dataset

**Scenario.** A model's behaviour depends on the data it was trained on as much as on the code. To rebuild a model, or to know whether two models saw the same data, you record a **fingerprint** of the training set: a hash that changes if any row changes, but not if the rows are merely read in a different order. And when the fingerprint changes, you want to know what changed.

Only the Python standard library is needed (`hashlib`, `json`).

**Task.** In `solution.py`. A row is a dict.

- `row_hash(row, fields)`: the SHA-256 hex digest of `json.dumps([row[f] for f in fields])`.
- `fingerprint(rows, fields)`: the SHA-256 hex digest of the row hashes, sorted and joined with `"\n"`. The same rows in any order give the same fingerprint. An empty list gives the hash of the empty string.
- `diff(old, new, key, fields)`: compare two versions of a dataset by their `key` field. Return `{"added": [...], "removed": [...], "changed": [...]}`, each a sorted list of keys: in `new` only, in `old` only, and in both but with a different `row_hash` over `fields`.
- `summary(old, new, key, fields)`: a one-line string `"+A -R ~C, same fingerprint: yes/no"` with the counts from `diff` and whether the fingerprints match.

**What if** you fingerprinted the file instead, byte for byte? Saving the same rows with another tool, in another order or with a different line ending would change the hash, and you would think the data had changed when it had not. Hash what the model sees.
