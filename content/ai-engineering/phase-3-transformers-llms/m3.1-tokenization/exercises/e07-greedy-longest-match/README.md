# E07. The longest piece first
**Scenario.** A partner sends you a finished vocabulary, a plain list of word pieces, but no merges. You still need to cut text with it, today. The simplest way is **greedy longest match**: at each place in a word, take the longest piece of the vocabulary that fits, and go on after it. Several real tokenizers (WordPiece in BERT, for example) cut text this way. It is fast and easy to explain, but it is not always the best cut, and you will find a word where it fails.

**Task.** `vocab` is a set of strings. A single character is always allowed, even if it is not in `vocab`, so that nothing is ever lost.

- `greedy_tokenize(word, vocab)`: the list of pieces. At each position, take the longest string in `vocab` that starts there. If none fits, take one character. Joined together, the pieces give the word again. An empty word gives `[]`.
- `tokenize_text(text, vocab)`: split the text on white space and cut every word with `greedy_tokenize`. One flat list.
- `fertility(texts, vocab)`: the mean number of pieces per word, over all words of all texts. Return 0.0 if there is no word. One piece per word is perfect; tokenizer researchers call this number *fertility*.
- `whole_word_share(texts, vocab)`: the share of words (of all words in all texts) that are a single piece. Return 0.0 if there is no word.
- `fewest_pieces(word, vocab)`: the **smallest possible** number of pieces for the word, with the same rule that single characters are always allowed. Use dynamic programming: `best[i]` is the fewest pieces for the first `i` characters.

**Hint.** The longest piece in `vocab` tells you how far ahead you must look. For `fewest_pieces`, `best[0] = 0`, and for each end `j`, try every start `i` where `word[i:j]` is in `vocab` or is one character.

**Why this is a piece of the project.** Fertility per language is the measurement behind Part B. You can compute it for any vocabulary, even one that you did not train.

**What if** the vocabulary holds `"ab"`, `"abc"` and `"cde"`? Greedy cuts `"abcde"` into `abc` `d` `e`, three pieces. `ab` `cde` needs only two. Every extra piece is paid for, in money and in context.
