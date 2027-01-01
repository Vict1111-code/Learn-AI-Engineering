# E05. Before embeddings: bag-of-words vectors

**Scenario.** A farmers' cooperative in Kano keeps its help notes for members in a spreadsheet: how to register, when payments arrive, what to do about a lost card. Before it pays for an embedding model, the manager asks: "Could we not just count the words?" You build the old way, a *bag of words*, so that you can see with your own eyes what it finds and, just as important, what it cannot find. Each note becomes a vector with one number per word of the vocabulary, and search is the cosine between vectors, exactly as in lesson 1.

You need NumPy (the browser has it).

**Task.**

- `preprocess(text, stop_words)` returns a list of tokens:
  1. lower-case the text;
  2. replace every character that is not a letter `a` to `z`, a digit or whitespace with a space (so punctuation disappears);
  3. split on whitespace;
  4. drop tokens that are in `stop_words`;
  5. *stem* each token with one simple rule: remove the **first** of the endings `"ing"`, `"ed"`, `"es"`, `"s"` that the token ends with, but only if at least 3 letters remain. So `"payments"` becomes `"payment"`, `"arrived"` becomes `"arriv"`, and `"bus"` and `"uses"` stay as they are.
- `build_vocabulary(token_lists, max_features)`: count how often each token occurs in all the documents together, keep the `max_features` most frequent (ties: alphabetical order decides), and return them as a list in **alphabetical** order.
- `count_matrix(token_lists, vocabulary)`: a NumPy array of shape `(number of documents, len(vocabulary))` where entry `[i, j]` counts word `j` in document `i`. Words outside the vocabulary are ignored.
- `search(query, docs, stop_words, vocabulary, k)`: preprocess the query and every document, build their count vectors, and return the `k` best `(index, score)` pairs by cosine similarity, best first, ties by lower index. A vector of all zeros has similarity 0.0 with everything. Round scores to 4 decimals.

**Why this is a piece of the project.** The project compares search methods on a golden set. A bag-of-words search is the honest baseline: if your embedding search does not beat it, something is wrong.

**What if** a member types "my money never came" and the note says "payment delayed"? They share no word, so the cosine is 0 and the note is never found. This is exactly the gap that embeddings close, and the reason keyword search alone is not enough (lesson 5). The reverse is also true: for a card number, counting words beats any embedding.

*Adapted from the 01 Edu subject [Natural Language Processing, exercises 6 and 7](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/natural-language-processing), rewritten for this course.*
