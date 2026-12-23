# E01. Bytes and pairs
**Scenario.** Your chatbot shows a strange "�" in the middle of Yoruba words, and only sometimes. To find the reason, you must know what a text really is for a computer: not letters, but bytes. The same bytes are also the starting point of every modern tokenizer.

**Task.**

- `to_ids(text)`: the UTF-8 bytes of the text as a list of numbers from 0 to 255.
- `from_ids(ids)`: back to text. Bytes that are not valid UTF-8 become `"�"` instead of an error.
- `bytes_per_character(text)`: the number of bytes divided by the number of characters, as a float. Return 0.0 for an empty text.
- `pair_counts(ids, counts=None)`: how often does each pair of neighbours occur? Return a dict from `(a, b)` to a number. If `counts` is given, add to it and return it. Pairs overlap: `[1, 1, 1]` contains `(1, 1)` twice.
- `merge(ids, pair, new)`: replace every occurrence of `pair` by the single number `new`, from left to right. Return a new list. Occurrences cannot overlap here: `[1, 1, 1]` becomes `[new, 1]`.
- `top_pair(counts)`: the pair with the highest count. For equal counts take the *smaller* pair, comparing the first number and then the second. Raise `ValueError` for an empty dict.

**What if** two pairs are equally frequent and you simply take the first one of the dict? Then the tokenizer depends on the order in which the text was read. Two people train on the same data and get two different vocabularies.
