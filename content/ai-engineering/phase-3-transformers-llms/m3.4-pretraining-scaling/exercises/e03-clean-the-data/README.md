# E03. Clean the data
**Scenario.** You collected 40 GB of text from Nigerian news sites for a new model. A first look shows trouble: the same press release in 300 papers, cookie banners, menus with nothing but links, and articles that differ only in the date. Each copy is a lesson that the model learns once more. You write the three filters that every serious pretraining starts with.

Only the Python standard library is needed.

**Task.**

- `normalize(text)`: lowercase, every character that is not a letter or a digit becomes a space, and all white space becomes single spaces, without spaces at the ends. Letters of all alphabets count, so `ọjà` stays as it is.
- `exact_duplicates(docs)`: the list of indexes to **keep**, in order: the first of every group of documents that are equal after `normalize`. Compare hashes (`hashlib.sha256`), not whole texts.
- `shingles(text, n=5)`: the set of all runs of `n` neighbouring words of the normalized text, each joined with single spaces. A text with fewer than `n` words, but at least one, gives one shingle with all its words. An empty text gives an empty set.
- `jaccard(a, b)`: the size of the intersection divided by the size of the union. Two empty sets have the similarity 1.0.
- `minhash(shingle_set, k=64)`: a list of `k` numbers. Number `i` is the smallest value of hash function `i` over all shingles. Use `hashlib.blake2b(s.encode(), digest_size=8, salt=i.to_bytes(16, "little"))` as function `i`, read as an integer with `int.from_bytes(..., "little")`. An empty set gives `k` times `2**64`.
- `similarity(a, b)`: the share of places at which two signatures are equal. For random hash functions, this is an estimate of the Jaccard similarity.
- `near_duplicates(docs, threshold=0.7, k=64)`: the indexes to keep, in order. A document is dropped if its estimated similarity to an **earlier kept** document is at least `threshold`.
- `looks_like_prose(text)`: `True` only if all three hold: at least 20 words, a mean word length between 3 and 10 characters, and at least 70% letters among the characters that are not white space. Words are split by white space here, without normalizing.

**What if** you compared every document with every other one, with full shingle sets? For 10 million documents that is 50 trillion comparisons. Signatures of fixed size are the first step. Real systems then put signatures into buckets, so that only documents in the same bucket are compared. Look for "locality-sensitive hashing".
