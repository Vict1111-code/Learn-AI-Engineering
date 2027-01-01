# E06. Cleaning that loses
**Scenario.** An older search tool for a Yoruba farming radio show "cleans" every text before it indexes it: lowercase, remove punctuation, remove accents "to make it simpler", drop small words. Listeners complain that a search for the word for *hoe* also finds the word for *husband*. You rebuild the classic cleaning, and then prove, with code, what it throws away.

**Task.**

- `strip_punctuation(text)`: remove every character of `string.punctuation` (the 32 ASCII signs `!"#$%&'()*+,-./:;<=>?@[\]^_{|}~` and the backtick). Keep everything else, spaces included.
- `strip_marks(text)`: decompose with `unicodedata.normalize("NFD", ...)`, drop every character whose `unicodedata.combining(c)` is not 0, and compose again with `"NFC"`. So `"ọkọ́"` becomes `"oko"`.
- `classic_clean(text, stopwords)`: lowercase, then `strip_punctuation`, then `strip_marks`, then split on white space, then drop the words that are in `stopwords` (a set of lowercase words without marks). Returns the list of words.
- `collisions(words, clean)`: `clean` is any function from text to text. Return a dict from each cleaned form to the **sorted** list of the *different* original words that give it, but only for forms with at least two different originals.
- `broken_round_trips(texts, encode, decode)`: the list of indexes `i` for which `decode(encode(texts[i])) != texts[i]`. This is the test that every modern tokenizer must pass with an empty list.

**Why this is a piece of the project.** Part C asks you to decide whether your tokenizer changes the users' text. This exercise gives you the evidence: a function that finds every pair of words that a cleaning step makes equal.

**What if** you only lowercase? Fewer collisions, but "Ade" the name and "ade" (a crown) become one. Every cleaning step is a decision about which differences do not matter, and a modern tokenizer makes none of them: it gives back exactly the text it received.

*Adapted from the 01 Edu subject [Natural Language Processing, exercises 1, 2 and 6](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/natural-language-processing), rewritten for this course.*
