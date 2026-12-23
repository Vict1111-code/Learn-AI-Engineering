# E01. From text to training pairs
**Scenario.** A radio station has transcripts of ten years of farming programmes and wants a search that understands that "maize" and "corn" belong together. No labels exist. The text itself will be the teacher, but first you must turn it into numbers.

**Task.**

- `tokenize(text)`: lower-case words. A word is one or more letters `a-z`, and may contain single hyphens or apostrophes *inside*, as in `twenty-one` or `don't`. Everything else separates words.
- `build_vocab(tokens, min_count)`: a dict from word to number. Number 0 is `"<unk>"`. The other words appear at least `min_count` times and are numbered from 1, the most frequent first. For equal counts, use alphabetical order.
- `encode(tokens, vocab)`: a list of numbers. Unknown words become 0.
- `skipgram_pairs(ids, window)`: a list of `(centre, neighbour)` for every position and every neighbour at most `window` places away, in the order of the text (left neighbours before right ones). Leave out every pair that contains `<unk>`, but do **not** close the gap: an unknown word still takes up a place.
- `negative_distribution(counts)`: for a list of counts, the probabilities proportional to `count ** 0.75`, as a NumPy array. Entry 0 (`<unk>`) always gets probability 0.

**What if** you numbered the words in the order in which a Python `set` returns them? The numbers could change from one run to the next. A saved model would then load without an error, and every word would have the meaning of another one.
