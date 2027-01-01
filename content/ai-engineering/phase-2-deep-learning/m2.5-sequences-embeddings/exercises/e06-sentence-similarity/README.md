# E06. Which question is the customer asking?

**Scenario.** A shoe shop in Aba answers customers on a chat line. Most messages are one of a few questions: "do you have this in size 43", "how much is delivery to Enugu", "can I return it". The shop already has word vectors (from your E02 code). The idea: turn each message into **one** vector, the average of its word vectors, and find the stored question that points in the most similar direction. You also write the "odd one out" test that your explorer needs.

**Task.** `table` is a NumPy array with one row per word, and `vocab` is a dict from word to row number.

- `cosine(u, v)`: the cosine similarity of two vectors, as a float. If either has length 0, return `0.0`.
- `similarity_matrix(E)`: for an array `E` of shape `(n, d)`, the `(n, n)` array of cosine similarities of all pairs of rows. A row of zeros has similarity 0 to every row, itself included. Use array operations, not a double loop.
- `sentence_vector(tokens, table, vocab)`: the mean of the rows of the **known** tokens. Unknown tokens are skipped. If no token is known, return zeros of length `table.shape[1]`.
- `best_match(tokens, questions, table, vocab)`: `questions` is a list of token lists. Return `(index, score)` of the question whose sentence vector has the highest cosine with the message. For equal scores, the lowest index.
- `odd_one_out(words, table, vocab)`: for each known word, compute the cosine between its vector and the **mean of the other known words**. Return the word with the lowest value (the first one for ties). Unknown words are ignored. Raise `ValueError` if fewer than 3 words are known.

**What if** a message is "I want to buy shoes, not return them"? The average contains "return" as much as "buy", and the best match may be the return question. An average knows which words were used, not how they were used. This is a real weakness, and it is why search systems later moved to models that read the whole sentence (Phase 4).

**What if** the message has only unknown words, such as "abeg wetin"? Its vector is all zeros, and every cosine is 0. Your shop must then hand the message to a person instead of guessing question 0.

**Why this is a piece of the project.** `odd_one_out` is one of the three functions of your explorer, and `similarity_matrix` draws the heat map of lesson 2 in one line. The zero-vector rules are the tests that the project brief asks for: "unknown words are handled in every explorer function".

*Adapted from the 01 Edu subject [Natural Language Processing with spaCy, exercises 3 and 4](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/natural-language-processing-with-spacy), rewritten for this course.*
