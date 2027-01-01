# E05. Words in a bag
**Scenario.** A team in Kano classifies customer messages for a mobile money service: "failed transfer", "reversal", "card blocked". Their first idea is the classic one: cut each message into words, keep the most frequent words as the vocabulary, and count them. Before they build on it, you measure what a vocabulary of whole words does with messages it has not seen: every new name, every typo and every word in Hausa becomes "unknown".

**Task.**

- `word_tokens(text, lower=True)`: the words of the text, in order. A word is a run of the characters that Python's `\w` matches (letters of every alphabet, digits, underscore), so `re.findall(r"\w+", text)` does it. With `lower=True`, lowercase the text first.
- `build_vocab(texts, max_words)`: a dict from word to number. Number 0 is always `"<unk>"`. Then the `max_words` most frequent words of all texts (after `word_tokens` with `lower=True`) get 1, 2, 3... in order of frequency. For equal counts, the word that comes first alphabetically wins. If there are fewer different words, take them all. Raise `ValueError` if `max_words < 1`.
- `encode_words(text, vocab)`: the numbers of the words of `text` (lowercased). A word that is not in `vocab` gets 0.
- `unknown_rate(texts, vocab)`: the share of all words in `texts` that get 0. Return 0.0 if there are no words at all.
- `bag_of_words(texts, vocab)`: a NumPy array of integers with one row per text and one column per vocabulary number. Cell `[i, j]` counts how often number `j` occurs in text `i`. Column 0 counts the unknown words. The order of the words is lost: that is why it is called a bag.

**Why this is a piece of the project.** Part D of the project asks what the tokenizer does to a model. A word vocabulary is the honest baseline: you will show in numbers how many words it cannot read, and a byte-level BPE reads all of them.

**What if** the vocabulary is trained on January's messages and a new bank name appears in March? Every message with that name loses its most important word. With bytes and BPE, the name is spelled from smaller pieces, and nothing is ever unknown.

**What if** you compare `"Transfer failed"` and `"failed transfer"` as bags? They are the same row. For counting topics this is fine. For "Ada pays Musa" against "Musa pays Ada" it is not, and Module 3.2 is about that.

*Adapted from the 01 Edu subject [Natural Language Processing, exercises 3 and 7](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/natural-language-processing), rewritten for this course.*
