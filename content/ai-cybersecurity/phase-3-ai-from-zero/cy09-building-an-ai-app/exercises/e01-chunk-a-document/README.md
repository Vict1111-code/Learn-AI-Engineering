# E01. Chunk a document

**Scenario.** Before a model can answer about a document, you split it into overlapping pieces (lesson 2). Overlap keeps a fact that straddles a boundary from being lost.

**Task.** Write `chunk(text, size, overlap)`.

- Split `text` into words on whitespace.
- Return a list of chunks, each a string of up to `size` words joined by single spaces.
- Consecutive chunks advance by `size - overlap` words, so they share `overlap` words.
- Assume `0 <= overlap < size`. For empty text, return `[]`.

**Hints.** `text.split()` gives the words. Step by `size - overlap`: `range(0, len(words), step)`. Each chunk is `" ".join(words[i:i+size])`. Stop when you run out of words.

**What if** `overlap` were `0`? A fact split across a boundary ("thirty | days") would never sit whole in one chunk, so a query about it could match nothing. Overlap is cheap insurance.

**This is a piece of the project.** Your retriever chunks every document with this first.
