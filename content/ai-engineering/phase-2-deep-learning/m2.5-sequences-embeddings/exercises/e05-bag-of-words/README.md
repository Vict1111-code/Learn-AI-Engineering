# E05. A bag of words for the call-in line

**Scenario.** A radio station in Ibadan runs a farming call-in show. Listeners also send text messages, about 3,000 a week, and two volunteers sort them by hand into "prices", "weather" and "pests". Before anybody trains a network, the station wants the oldest baseline there is: clean each message, count its words, and let a simple model look at the counts. You write the cleaning and the counting.

**Task.** Write five functions. Use only the standard library and NumPy.

- `clean(text)`: a list of words. Lower-case the text, replace every character of `string.punctuation` by a space, and split on white space. `"Yam PRICE, up!!"` gives `["yam", "price", "up"]`.
- `drop_stop_words(tokens, stop_words)`: the tokens without those in the set `stop_words`, in the same order.
- `stem(word)`: a very small stemmer. Try the endings `"ing"`, `"ed"`, `"es"`, `"s"` in this order. Remove the **first** one that the word ends with, but only if at least 3 letters are left. Otherwise return the word unchanged. So `"planting"` gives `"plant"`, `"rains"` gives `"rain"`, and `"gas"` stays `"gas"`.
- `bag_of_words(docs, max_features)`: `docs` is a list of token lists. Keep the `max_features` words with the highest total count over all documents (for equal counts, the alphabetically first). Return `(vocab, M)`: `vocab` is that list of words **in alphabetical order**, and `M` is a NumPy array of shape `(len(docs), len(vocab))` with `M[d, j]` = how often word `vocab[j]` appears in document `d`. Words outside the vocabulary are not counted. If `max_features` is larger than the number of distinct words, keep them all.
- `binary(M)`: the same shape, with 1 where a word appears at least once and 0 elsewhere, as integers.

**Hints.** `str.maketrans(string.punctuation, " " * len(string.punctuation))` replaces all punctuation in one call. `collections.Counter` counts, and `sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))` gives the order for choosing.

**What if** the message is "Musa sold maize to Ada" and another is "Ada sold maize to Musa"? They get exactly the same row. A bag of words knows *which* words were used, never in which order. For sorting messages by topic that rarely matters. For "who paid whom" it is fatal, and that is why lessons 3 and 4 need a model that reads in order.

**What if** you chose the vocabulary on all messages, the test week included? The test week would have helped to build the model that is tested on it. Choose the vocabulary on the training messages only, exactly as with the vocabulary of E01.

**Why this is a piece of the project.** Your explorer needs a baseline that any reader understands. The counts of this exercise are also the raw material of lesson 2: a count of words per *document* is one step away from a count of words per *neighbour*.

*Adapted from the 01 Edu subject [Natural Language Processing, exercises 6 and 7](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/natural-language-processing), rewritten for this course.*
